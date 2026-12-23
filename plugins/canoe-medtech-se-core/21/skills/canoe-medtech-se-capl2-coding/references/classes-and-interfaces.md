# Classes, Interfaces, Generics and Resource Management

This file OWNS functions and closures, classes and their members, inheritance, interfaces, generics, `extend`, operator overloading, and the deterministic resource management (`deinit`, `defer`, reference counting). Structs and tuples are in `variables-and-types.md`.

## Functions

```capl2
bool Func(in int param1, int param2 /* also in */,
          out double param3, inout bool param4)
{
  param3 = (double)(param4 ? param1 + param2 : param1 - param2);
  param4 = !param4;
  return param3 > 0;
}
```

Parameter directions:

| Direction | Meaning |
|---|---|
| `in` (default) | value passed into the function; **cannot be modified**, including array elements and struct members |
| `out` | value passed back; the function **must** assign it before returning |
| `inout` | passed in and (usually) changed |

The direction must be repeated **at the call site**, so a reader sees which arguments are modified. For `out` you may declare the variable inline, or discard it with `_`.

```capl2
var ret = Func(1, 2, out sum, inout doAdd);
ret = Func(7, 3, out var diff, inout doAdd);      // inline declaration
ret = Func(7, 3, out _, inout doAdd);             // ignore the out value
```

An expression-bodied function uses `=>`:

```capl2
int64 Doubled(int64 x) => x * 2;
```

### Named parameters

```capl2
var ret = Func(param1: 1, param2: 2, param3: out sum, param4: inout doAdd);
var r2  = Func(param3: out var s, param2: 2, param4: inout doAdd, param1: 1);   // any order
var r3  = Func(1, 2, param3: out double sum2, param4: inout doAdd);             // mixed
```

Positional arguments may precede named ones, never the other way round. Use names when a function takes several parameters of the same type — `t.SetCyclic(firstDuration: 100ms, period: 200ms)` is the canonical example.

### Closures

Unnamed functions defined inline. Parameter list, `=>`, body; a single-expression body needs no `return`. Captured variables and parameters of the enclosing function behave as `in` parameters of the closure.

```capl2
int[] myList = [1, 2, 3, 4];
var sum = myList.Fold(0, (int a, int b) => a + b);
var value = 3;
var pos = myList.Find((int a) => a == value);            // captures value
var orderGreater = (int a, int b) => { return b - a; };  // stored in a variable
myList.Sort(orderGreater);
```

When the closure is written directly as an argument, the parameter types can usually be omitted, and a single parameter needs no parentheses:

```capl2
var sum = myList.Fold(0, (a, b) => a + b);
var pos = myList.Find(a => a == value);
myList.Sort((a, b) => b - a);
```

## Classes

```capl2
class Hello {
    String name;                                  // property (internal by default)
    public init(String n) { name = n; }           // constructor
    public void Greet() { Write("Hello, {name}!"); }
}

on start {
    var hello = Hello("CAPL 2");                  // no 'new'
    hello.Greet();
}
```

Instantiate by calling the type name — there is no `new`. Classes are **reference types**: assignment copies a reference and increases the reference count.

Member visibility: `private`, `internal` (same module, default), `public`.

### Properties

```capl2
class A {
    int p1;                    // simple
    int p2 = 4;                // with initial value
    var p3 = foo();            // type inferred from foo()
}
```

Getters and setters go in braces after the property, before any initial value. Inside `set`, `value` is the incoming value and `backing` accesses the generated underlying storage. Shorten a default accessor to `get;` / `set;`, and a simple getter to `get => expr;`. A property with custom accessors that neither use `backing` nor use a default accessor has no underlying storage.

```capl2
class B {
    public int P1 {
        get;
        set { Write("New value for P1: {value}"); backing = value; }
    } = 4;
    public int P2 { get => P1; }        // read-only, computed
}
```

The `set` method is **not** called for the initial value.

`static` properties belong to the class, not to instances, and follow the global-variable rules (constant initializer only). `const` properties are class-level constants.

```capl2
class C {
    public static int StaticProperty = 1;
    const ConstantProperty = 2;
}
Write("{C.StaticProperty} {C.ConstantProperty}");
```

### Methods

Methods access all properties, including private ones. Inside an instance method `this` is the instance and may be omitted when accessing a member. `static` methods have no `this` and see only static members; call them on the class name.

```capl2
class A {
    static int SP = 1;
    int p2 = 2;
    int SomeMethod(int param) { p2 += param + SP; return p2; }
    static int StaticMethod(int param) { SP += param; return SP; }
}

var a = A();
var x = A.StaticMethod(2);
var y = a.SomeMethod(2);
```

### Constructors

Declared as `init(parameters)` — no name, no return type. A constructor **must** initialize every property that has no initial value, and may only call methods **after** all properties are initialized (so a method can always assume valid state). Property initializer expressions run before the constructor, in declaration order, and may only read previously initialized properties and not call methods.

Consequence: a property with a setter cannot be assigned in the constructor (that would call a method); give it an initial value at the declaration instead.

```capl2
class A {
    int i;
    String s;
    public init() = default;              // ask for the default constructor explicitly
    public init(int j) {
        init();                           // delegate first, then modify
        i = j;
    }
    public init(int j, String s) {
        init(j);
        this.s = s;
    }
}
```

- **Default constructor**: if you declare no constructor, you get a parameterless one that zeroes numbers, nulls optionals, empties strings and default-constructs class properties. If a class property has no parameterless constructor, the default constructor cannot be generated and the compiler reports it.
- `= default` gives you the default constructor even when you declared others.
- **Delegation**: call another constructor of the same class with `init(...)`. You must *not* initialize properties before delegating — the delegate would overwrite them.
- A constructor may `throw`; already-initialized properties are destroyed on the way out.

## Inheritance

Single base class, written after a colon. A base-class variable can hold a subclass instance; going back down needs an explicit cast.

```capl2
class Base {
    int a = 0;
    public void BaseMethod() { Write("BaseMethod"); }
}
class Derived : Base {
    public void DerivedMethod() { Write("a is {a}"); }
}

Base b = Derived();
b.BaseMethod();
Derived d = (Derived)b;
```

### Overriding

```capl2
class Base {
    public void SomeMethod() { Write("Base"); }
}
class Derived : Base {
    public override void SomeMethod() { super.SomeMethod(); Write("Derived"); }
}
```

- Write `override` so the compiler verifies you actually replaced the intended method.
- `super.X()` calls the base implementation.
- `abstract` on a method means subclasses must override it; the method has no body, and a class with an abstract method must itself be `abstract`. Inheriting an abstract method without overriding keeps the class abstract.
- `final` forbids further overriding.
- Properties override the same way (`override int64 P { get => 7; }`), require the **exact same type** (no covariance), and must redefine every accessor the base declared — extra accessors may be added. Overriding a property does not create a second backing field.

### Constructor order in a subclass

1. Initialize the subclass's own properties.
2. Call the base constructor (`super.init()` / `super(...)`), unless you delegate to another constructor of the same class.
3. Only then call methods or use inherited properties.

If you call no method and no base constructor yourself, the base's default constructor runs at the end of yours.

## Interfaces

An interface specifies constructors, properties and methods. All members are implicitly `public`; a visibility modifier is `error[1238]`. Instance member *variables* cannot be declared (`error[1240]`), but `const` / `static` members and nested types can.

```capl2
interface I1 {
    init();                        // implementers must have a parameterless constructor
    int P { get; }
    void Foo(int param);
}
interface I2 { void Bar(); }
interface I3 : I2 { void Baz(); }

class C : I1, I3 {
    public init() {}
    public int P { get; } = 1;
    public void Foo(int param) { Write("{param + P}"); }
    public void Bar() {}
    public void Baz() {}
}

I1 i = C();
i.Foo(2);
```

- A class has **at most one base class and any number of interfaces**; the base class must come **first** in the derivation list (`error[1241]`).
- Interfaces may derive from other interfaces, but cannot override inherited members.
- `override` on an interface implementation is optional — required only when the interface provides a default implementation.
- An `abstract` class need not implement everything; missing members stay abstract.

### Default implementations

```capl2
interface IPrintable2 {
    String Name { get; }
    void Print();
    void PrintWithName() { Write("From {Name}:"); Print(); }
}
```

A property accessor **without** a body must be implemented by the class (no automatic `backing` forwarding, unlike class properties). A default accessor body may not use `backing` (`error[1249]`).

### `ThisType`

Refers to the concrete implementing type. Allowed in static method signatures, constructor arguments and instance method return types. A `ThisType` method cannot have a default implementation, and every subclass must re-implement it.

```capl2
interface ICloneable {
  [AutoGenerated]
  init(ThisType other);
  ThisType Clone();
}
class C : ICloneable { public C Clone() { return C(); } }
```

### Implementation by delegation

```capl2
interface I { void Run(); }
class IImpl : I { public void Run() {} }
class C : I {
    private IImpl myI = IImpl();
    implement I by myI;             // generates: override void Run() { myI.Run(); }
}
```

Only methods you do not implement yourself are generated. Constructors and `ThisType` methods are never delegated (`error[1246]`), and you cannot delegate to an instance of a subclass (`error[1252]`).

### Casting to an interface

```capl2
I i1 = (I)5;      // non-class type: explicit cast, creates a boxed copy
I i2 = (I)C();    // explicit
I i3 = C();       // classes convert implicitly
```

Classes keep reference semantics through the interface. **Non-class types are copied** into the boxed object, so later changes to the original are not visible through the interface — and the cast costs time proportional to the value's size.

## Generics

Type parameters in angle brackets, conventionally `T`.

```capl2
void Swap<T>(inout T t1, inout T t2) { T temp = t1; t1 = t2; t2 = temp; }

class Stack<T> {
    T[] elements = [];
    public void Push(T element) { elements.Append(element); }
    public T? Pop() { return elements.RemoveLast(); }
}

Swap(inout i, inout j);        // T inferred from the arguments
var stack = Stack<int>();      // no arguments to infer from -> specify explicitly
```

To call methods on a type parameter, constrain it to an interface — either inline or with a `where` clause for several constraints:

```capl2
T CloneAndShrinkToFit<T : IShape>(T t, double maxArea) { /* ... */ }

T CloneAndShrinkToFit<T>(T t, double maxArea) where T : IShape, ICloneable { /* ... */ }
```

## Extending types

`extend <Type> { ... }` adds methods to an existing type without changing it — useful for types from modules you cannot edit. `this` is the extended value, and only its **public** members are reachable.

```capl2
import analysis;

extend String {
  void PrintAsWarning() {
    analysis::WriteWindow.ProgramPage.Write(analysis::WriteSeverity.Warning, this);
  }
}
```

`extend <Type> : <Interface> { ... }` adds an interface implementation. Such a block may **only** implement that interface, not add other methods, and all its members must be implemented in this one block. Extensions work on any non-class, non-interface type — which is how structs and enums gain interfaces (`error[1251]` if you try it on a class or interface).

```capl2
struct Point { double x; double y; }

extend Point : IPrintable { String ToString() { return "Point({x}, {y})"; } }
extend Point : IEquatable { }        // compiler generates Equals from the members
```

An extension exported from a module needs a `using namespace` / `using import` at the use site, because it cannot be namespace-qualified.

## Operator overloading

| Interface | Operators |
|---|---|
| `IEquatable` | `==`, `!=` (requires `bool Equals(IEquatable other)`) |
| `IComparable` | `<`, `<=`, `>`, `>=`, and `==`/`!=` if `IEquatable` is not also implemented (requires `int64 Compare(IComparable other)`) |

`Compare` returns negative / zero / positive for less / equal / greater. The compiler **generates** these methods when every member (including base-class members) is itself comparable — primitives, `char`, `String` and `double` always are. Because generation must remain possible in subclasses, an implementation of an `[AutoGenerated]` method must not be `final` (`error[1255]`).

## Value classes

`value class` gives a class **value semantics**: stack-allocated, copied on assignment. Suitable for very small classes such as handle wrappers.

```capl2
value class MyType {
  public init(String param) { handle = GetHandleFromCaplDll(param); }
  public void DoSomething() { DoSomethingInCaplDll(handle); }
  private int64 handle;
}
```

All members are automatically `final`, and a derived value class may only add `const`, `static` or computed properties — never data.

Many runtime types are value classes (`Timer`, `Sysvar`, `Signal`, `can::Frame`, DO member handles).

## Resource management

### Reference counting and lifetime

Reference-type objects are destroyed when the last reference is dropped — at the end of a scope, on reassignment, or when an optional is set to `null`. A cycle detector reclaims reference cycles, so no weak references are needed; it also acts as the memory reclaimer (tune it via the `core::gc` module: `CollectCycles()`, `ConfigureGCTimer(...)`).

```capl2
on start {
    A? a = A();
    a.b = B();
    a.b.a = a;        // cycle
    a = null;         // cycle detected, both objects destroyed
}
```

### Destructors

`deinit { ... }` runs when the instance is destroyed, **before** its members are destroyed.

```capl2
class A { deinit { Write("A destroyed"); } }
class B { deinit { Write("B destroyed"); } A a; }

on start { var b = B(); }
// B destroyed
// A destroyed
```

A destructor cannot be declared `throws`; an uncaught exception inside one aborts the program. Objects reclaimed by the **cycle detector** do not run destructors — do not rely on `deinit` in a class that can participate in a cycle.

### `defer`

Runs a statement or block when the enclosing scope is left, no matter how (normal exit, `return`, exception, abort).

```capl2
on start {
    defer { Write("handler finished"); }
    {
        SomeNamespace.SomeObject.BeginStructUpdate();
        defer SomeNamespace.SomeObject.EndStructUpdate();
        SomeNamespace.SomeObject.SomeMember = 1;
        SomeNamespace.SomeObject.AnotherMember = 2;
    }
}
```

Prefer `defer` over writing a throwaway class with a destructor for a single cleanup action.

## Common Mistakes

### Omitting the direction at the call site

```capl2
// WRONG
var ret = Func(1, 2, sum, doAdd);
```

```capl2
// RIGHT
var ret = Func(1, 2, out sum, inout doAdd);
```

Directions are mandatory at the call so that modified arguments are visible when reading the call, not only the declaration.

### Using `new` to create an instance

```capl2
// WRONG
var hello = new Hello("CAPL 2");
```

```capl2
// RIGHT
var hello = Hello("CAPL 2");
```

CAPL 2 has no `new` keyword; a constructor is called like a function on the type name.

### Calling a method before all properties are initialized

```capl2
// WRONG
class A {
    int k;
    public init(int v) { Print(); k = v; }     // Print() runs on invalid state
    void Print() { Write("{k}"); }
}
```

```capl2
// RIGHT
class A {
    int k;
    public init(int v) { k = v; Print(); }
    void Print() { Write("{k}"); }
}
```

The rule exists so that any method can assume every property holds a valid value.

### Assigning a property with a setter inside the constructor

```capl2
// WRONG — the setter is a method, so it cannot run during initialization
class B {
    public int P { get; set { backing = value; } }
    public init(int v) { P = v; }
}
```

```capl2
// RIGHT — give it an initial value at the declaration
class B {
    public int P { get; set { backing = value; } } = 0;
    public init() = default;
}
```

Property initializers run before the constructor, and a constructor may not call methods before all properties are initialized.

### Putting the base class after an interface

```capl2
// WRONG — error[1241]
class C : I1, Base, I2 {}
```

```capl2
// RIGHT
class C : Base, I1, I2 {}
```

The single base class must be the first entry in the derivation list; everything after it is interpreted as an interface.

### Adding extra methods to an interface extension

```capl2
// WRONG — an interface extension may only implement that interface
extend Point : IPrintable {
  String ToString() { return "Point({x}, {y})"; }
  double Length() { return Sqrt(x*x + y*y); }
}
```

```capl2
// RIGHT — split into two extension blocks
extend Point : IPrintable { String ToString() { return "Point({x}, {y})"; } }
extend Point { double Length() { return math::Sqrt(x*x + y*y); } }
```

An `extend T : I` block is exactly the implementation of `I` for `T`; unrelated members belong in a plain `extend T` block.

### Relying on `deinit` in a class that forms reference cycles

```capl2
// WRONG — the cycle detector frees these without calling deinit
class Node { public Node? peer; deinit { CloseHandle(); } }
```

```capl2
// RIGHT — release the resource explicitly, e.g. with defer or an explicit method
class Node {
  public Node? peer;
  public void Close() { CloseHandle(); }
}
```

Destructors are only guaranteed for objects destroyed by reference counting; cycle-collected objects skip them.
