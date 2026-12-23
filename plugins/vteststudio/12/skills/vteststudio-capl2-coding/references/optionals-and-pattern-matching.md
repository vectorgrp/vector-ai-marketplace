# Optionals and Pattern Matching

Optionals and patterns are the same mechanism seen from two sides: an optional expresses "there may be no value", and a pattern is how you find out safely. This file OWNS `T?`, `null`, `!`, `?.`, `??`, the `is` expression, `switch` expressions, and the pattern catalogue.

## Optionals

Class instances in CAPL 2 can **never** be `null`. To express absence, add `?` to any type: `int64?`, `String?`, `C?`, `Point?`. Optionals of optionals are not allowed.

```capl2
int? opt1 = null;
int? opt2 = 2;
```

Optionals appear all over the runtime API: `await ... for <timeout>` returns an optional (`null` on timeout), `try?` returns an optional (`null` on exception), `Find` returns an optional, `TimeToElapse()` returns `Time?`.

There are five ways to get at the value:

### 1. Pattern matching (preferred)

```capl2
int? someOptional = ReadValue();
if (someOptional is int i) {
  // i is the contained value
}

switch (someOptional) {
  case int i => Write("Value is {i}");
  case null  => Write("No value");
}
```

### 2. Unwrap `!`

```capl2
void Use(int64? val) { int64 intVal = val!; }
```

`!` yields the contained value and **aborts at runtime** if the optional is empty. Use it only where the value is guaranteed to be present; otherwise prefer `is`, `?.` or `??`.

### 3. Optional chaining `?.`, `?[]`, `?[:]`

If the optional holds a value, the operation runs; if it is `null`, nothing is evaluated at all — not the indices, not the arguments, not the right-hand side of an assignment.

```capl2
class C { int64[] list; }
void Use(C? c) {
  var size = c?.list.Size;      // int64?  — chain ends at the last member access
}

class D { D? child; }
void Use2(D? d) {
  D? grandchild = d?.child?.child;    // no double optional; start a new chain with ?
}

void Use3(C? c) {
  if (c?.Print() != null) { /* Print() was executed */ }   // void? tells you if it ran
}
```

Chaining continues through member, subscript, slice, call and assignment expressions, and ends by producing an optional of the result. If a link naturally returns an optional, the chain terminates there — the result stays single-optional.

Chaining uses **copy-restore**: the underlying value is copied into a temporary for the duration of the chain and written back afterwards, so any other modification of the same optional *during* the chain is lost.

### 4. Null coalescing `??`

```capl2
int64? o1 = 5;
int64? o2 = null;
int64 c1 = o1 ?? 0;      // 5
int64 c2 = o2 ?? 0;      // 0
```

### 5. Comparison against `null`

```capl2
void Use(int64? val) {
  if (val != null) { Write("The value is {val!}"); }
}
```

Optionals do **not** implicitly convert to `bool`; the explicit `!= null` is required.

### Optionals and strings

Interpolating an optional prints the value or the literal `null` — no unwrapping needed.

```capl2
int? val = 3;
Write("The value is {val}");    // "The value is 3"
val = null;
Write("The value is {val}");    // "The value is null"
```

### Optionals for lifetime control

Setting an optional to `null` releases the referenced object deterministically:

```capl2
io::TextFile? aFile;
aFile = TextFile("MyFile.txt");   // opened
aFile = null;                     // destroyed, file closed
```

## The `is` expression

`<expression> is <pattern>` is a boolean expression. `is` is left-associative and binds tighter than the logical operators.

```capl2
void Func(Shape s, Shape? sopt, String? optLine) {
  if (s is Square sq) { sq.SetLength(23); }              // runtime type check + bind
  if (sopt is null) { return; }
  if (optLine is String line) { Write(line); }
  if (s is Square sq2 && s is IPrintable p) { p.Print(sq2.Area()); }
}

while (ReadLine() is String line) { Process(line); }     // loop until null
```

## The `switch` expression

A `switch` **expression** returns a value; replace `:` with `=>`. Instead of `default`, use the anything pattern `case _`.

```capl2
var result = switch (x) {
  case 1  => x + 1;                              // expression branch
  case 2  => { Write("case 2"); break 42; }      // block branch: break with a value
  case 3  => throw SomeException();              // branch that throws
  case _  => 0;
};
```

Rules:

- Every branch's result type must be implicitly convertible to the first branch's type.
- In a block branch you must either `break <value>;` or leave the enclosing scope (`return`, `throw`). A path that does neither is a compile error.
- If the result type is `void`, a plain `break;` ends the branch.
- **Coverage is checked**: the patterns must cover all possible values, otherwise `error[1165]`. A branch that can never match produces `warning[5064]`; branches after full coverage produce `warning[5062]`.

A `switch` **statement** also exists, with `case ...:` labels, no implicit fallthrough (so `break` is optional) and a `default` label.

### `where` conditions

```capl2
enum E { A, B, C, D, E, F }

var m = switch (e) {
  case E.A or E.C       => 1;
  case E.B where c == 3 => 2;
  case E.B              => 3;
  case _                => 0;
};
```

If the pattern matches but the `where` condition is false, evaluation continues with the next branch. `where` is available in `switch` and `catch`.

## Pattern catalogue

### Constant patterns

Constants, literals, enum values and `null`. The pattern type must be implicitly convertible to the expression type; a non-constant variable is `error[1170]`.

```capl2
const c = 42;
if (s is "Test") { }
if (x is 3) { }
if (x is c) { }
if (e is E.A) { }
if (line is null) { }
// if (x is 128) { }   // error: 128 is not convertible to int8
```

### Type patterns

Match when a cast would succeed. For an optional, the pattern matches when it *contains* a convertible value. A pattern variable may be declared and receives the converted value; `var` always matches.

```capl2
if (x is int32) { }
if (sopt is Square sq) { }      // == (sopt != null && sopt! is Square)
switch (SomeFunction()) {
  case 1     => Case1();
  case 2     => Case2();
  case var x => SomeOtherFunction(x);
};
```

Scope of a pattern variable: the condition plus the following block — **not** the `else` branch. In `switch`/`catch` it is the optional `where` condition plus that branch, so the same name may be reused in several branches. Pattern variables cannot be `const`, and a *potentially* uninitialized one is a compile error:

```capl2
if ((s is Square sq) || (s is Circle)) {
  sq.SetLength(15);         // error: sq uninitialized if s is a Circle
}
```

Tuple types cannot appear in a type pattern — use a destructuring pattern.

### Anything pattern `_`

Matches everything; the default case in `switch` and `catch`, and the way to ignore components in a destructuring pattern.

### `or` patterns

```capl2
if (s is Circle or Square) { }
if (t is (0 or 1, Square sq)) { }
// if (s is Circle or Square sq) { }   // error[1171]: sq may be uninitialized
```

Declaring a variable inside an `or` subpattern is an error, because it might not be initialized.

### Destructuring patterns

Match tuples and structs component-wise; nestable. The number of subpatterns must equal the number of components.

```capl2
(int32, Shape) t = GetTuple();
switch (t) {
  case (int32 x, Square sq) => Case1(x, sq);
  case (42, var s)          => Case2(s);
  case (_, Circle c)        => Case4(c);
  case (_, _)               => Default();
};
```

For structs the subpatterns match members in declaration order. You may name members instead — but then **all** direct subpatterns must be named, and you may finish with `...` to ignore the remaining members. Member names do not declare variables; use a type pattern for that.

```capl2
struct S { int32 a; double b; S2 str; }
struct S2 { int32 c; }

switch (s) {
  case {   2,    4.1,   _         } => Write("case 1");
  case {a: 3, b: var b, str: { 4 }} => Write("case 2, s.b = {b}");
  case {      b: 4.1,   ...       } => Write("case 3");
  case _                            => Write("case 4");
};
```

### Patterns in `catch`

```capl2
try {
  ReadFile(GetFilePath());
} catch (IOException e) {
  Write(e.Message());
} catch (_) {
  Write("everything except IOException");
}
```

See `error-handling.md`.

## Common Mistakes

### Testing an optional as a boolean

```capl2
// WRONG — optionals do not convert to bool
if (maybeValue) { Use(maybeValue!); }
```

```capl2
// RIGHT
if (maybeValue is int64 v) { Use(v); }
// or
if (maybeValue != null) { Use(maybeValue!); }
```

The implicit conversion is deliberately absent because `if (opt)` reads ambiguously when the contained value is itself falsy.

### Unwrapping with `!` without a guarantee

```capl2
// WRONG — aborts the handler if the timeout hit
var result = await ValueMatch(EngineSpeed, 2000rpm) for 5s;
Write("reached {result!}");
```

```capl2
// RIGHT
var result = await ValueMatch(EngineSpeed, 2000rpm) for 5s;
if (result is RevolutionsPerMinute speed) { Write("reached {speed}"); }
else { TestStepFail("timeout"); }
```

`!` is an assertion, not a conversion; use it only where the value is provably present.

### Forgetting the default case in a `switch` expression

```capl2
// WRONG — error[1165]: not all cases covered
var s = switch (code) {
  case 1 => "one";
  case 2 => "two";
};
```

```capl2
// RIGHT
var s = switch (code) {
  case 1 => "one";
  case 2 => "two";
  case _ => "other";
};
```

`switch` expressions are exhaustiveness-checked; only an enum whose values are all listed can omit the anything pattern.

### A block branch that does not `break` with a value

```capl2
// WRONG — the branch produces no result
var result = switch (x) {
  case 4 => { x++; }
  case _ => 0;
};
```

```capl2
// RIGHT
var result = switch (x) {
  case 4 => { x++; break x; }
  case _ => 0;
};
```

Every block branch of a non-`void` switch must leave the switch with a value via `break <value>;` or jump out of the enclosing scope.

### Declaring a pattern variable inside an `or` pattern

```capl2
// WRONG — error[1171]
if (shape is Circle or Square sq) { sq.SetLength(4); }
```

```capl2
// RIGHT — split into branches
if (shape is Square sq) { sq.SetLength(4); }
else if (shape is Circle) { /* ... */ }
```

Only one alternative of an `or` pattern actually matches, so a variable bound in one of them may be uninitialized in the other.

### Using a pattern variable in the `else` branch

```capl2
// WRONG — sq is out of scope here
if ((s is Square sq) && sq.GetLength() > MAX) { sq.SetLength(MAX); }
else { Write("length = {sq.GetLength()}"); }
```

```capl2
// RIGHT
if (s is Square sq) {
  if (sq.GetLength() > MAX) { sq.SetLength(MAX); }
  else { Write("length = {sq.GetLength()}"); }
}
```

A pattern variable is scoped to the condition and the *then* block; the `else` branch is reached exactly when the pattern did not match.
