# Collections: Lists, Arrays, Slices, Maps

CAPL 2 has four container forms with **four different type syntaxes**. Getting them mixed up is the most common collection bug.

| Form | Type syntax | Size | Semantics | Typical use |
|---|---|---|---|---|
| **List** | `T[]` | variable | reference type | general-purpose collection — the default |
| **Array** | `T[N]` | fixed | value type (copied) | struct members, binary layouts, real-time code |
| **Slice** | `T[:]` | fixed view | view into a list/array | function parameters, CAPL 1 / native interop |
| **Map** | `V[K]` | variable | reference type | key → value lookup |

## Lists — `T[]`

```capl2
int[] emptyList = [];
int[] someList = [1, 2, 3, 4];
var stringList = ["Red", "Yellow", "Green"];
int[] zeroList = [0; 10];                  // 10 copies of 0
String[] blanks = [""; 5];                 // 5 empty strings
```

All elements must share a common type. `[value; count]` is the repeat initializer — note the **semicolon**.

```capl2
var someList = [1, 2, 3];
someList.Append(4);        // [1, 2, 3, 4]
someList.Insert(1, 5);     // [1, 5, 2, 3, 4]
someList.Remove(2, 1);     // [1, 5, 3, 4]
```

Properties and methods: `Size`, `Capacity`, `IsEmpty`, `Append`, `Insert`, `Remove`, `RemoveLast`, `Clear`, `Get(index)` (returns an optional), `Find(predicate)`, `ReverseFind(predicate)`, `Sort(comparator)`, `Fold`, `Iterator()`.

### Multi-dimensional lists

```capl2
int[,] list2Dim = [[0;0];0];
list2Dim.Append([0;0]);
list2Dim[0].Append(1);
list2Dim[0].Append(2);
int val = list2Dim[0][1];
val = list2Dim[0,1];                       // equivalent
```

## Arrays — `T[N]`

An array has a fixed size given **inside** the brackets and is a **value type**: assignment copies the contents, and its element type must itself be a value type. Passed as an `in` parameter it is read-only.

```capl2
int32[3] x = [1, 2, 3];
var y = x;          // copies the array
x[1] = 4;           // y[1] is still 2
```

Use arrays for struct members and data structures that must match a bus frame or a C layout. For ordinary internal data, prefer a list.

## Slices — `T[:]`

A slice is a fixed-length **view** into a list or an array. The explicit type `T[:]` may only be used for **function parameters**, never for variables or class properties. A local slice may be stored with `var` as long as it does not outlive its source.

```capl2
void PrintSlice(int[:] slice) {
    Write("Slice length is {slice.Size}");
    for (int element : slice) { Write("  {element}"); }
}

on start {
    int[] list = [1, 2, 3, 4];
    int[4] array = [5, 6, 7, 8];
    PrintSlice(list[1:3]);        // 2, 3
    PrintSlice(array[0:1]);       // 5
    PrintSlice(array[2:]);        // 7, 8
}
```

Slicing an **array** yields a slice whose element writes hit the original array. Slicing a **list** yields a new list that shares storage until either side is modified (copy-on-write). Lists are implicitly convertible to slices when passed to a slice parameter. CAPL 1 and native-library array parameters appear to CAPL 2 as slices — see `interop.md`.

## The slicing operator `[start:end]`

Both positions are optional; `start` is included, `end` excluded.

```capl2
var myList = [1, 2, 3, 4, 5];
var l1 = myList[1:4];   // [2, 3, 4]
var l3 = myList[:1];    // [1]
var l4 = myList[4:];    // [5]
var l5 = myList[:];     // whole list
var l6 = myList[2:2];   // [] (empty)
var l7 = myList[:-1];   // [1, 2, 3, 4]  — negative indices count from the end
var l8 = myList[-3:-2]; // [3]
```

Invalid indices (out of bounds, `start > end`) **abort** the handler or test case. On strings the operands are iterators rather than indices (see `strings.md`).

## Maps — `V[K]`

The value type comes first, the key type in brackets: `String[Languages]` is "String indexed by Languages".

```capl2
enum Languages { English, French, German }

on start {
    String greetings[Languages] = [
        Languages.English: "Hello",
        Languages.French:  "Salut",
        Languages.German:  "Hallo"];

    var greeting = greetings[Languages.French];      // aborts if the key is absent
    var maybe = greetings.Find(Languages.German);    // optional String
    if (maybe is String s) { Write(s); }
}
```

Methods: `Size`, `IsEmpty`, `Contains(key)`, `Insert(key, val)` (**insert-if-absent** — does *not* overwrite an existing key; assign via `map[key] = val` for that), `Find(key)` → optional, `FindOrInsert(key, val)`, `Remove(key)`, `RemoveAll(predicate)`, `InsertAll(iterable)`, `Keys()`, `Values()`, `Clear()`.

`V[K]` is an **unordered** (hash) map: amortized constant-time insert/remove/lookup, but iteration order is undefined. When you need a defined order, use `OrderedMap<K, V>` (a binary tree) — note that its type parameters are written `<Key, Value>`, the reverse of the `V[K]` shorthand.

```capl2
OrderedMap<int, String> sorted = [1: "Hallo", 3: "World"];
for (var keyValuePair : sorted) {
  Write("Key {keyValuePair[0]} - Value {keyValuePair[1]}");
}
```

## Iteration

A `for (var x : collection)` loop works on anything implementing `Iterable`. Iterating a map yields **tuples** of key and value; `Keys()` and `Values()` iterate one side only.

```capl2
for (var entry : greetings) {
    var (language, greeting) = entry;
    Write("In {language}: {greeting}");
}
for (var key : greetings.Keys()) {
    Write("In {key}: {greetings[key]}");
}
```

Ranges are iterable too: `for (var i : 0..<3)`.

## Iterator algorithms

`Iterator()` gives an iterator that carries adapter methods; chain them and finish with a consuming call.

| Adapter | Effect |
|---|---|
| `Map(func)` | transform each element |
| `FlatMap(func)` / `Flatten()` | map to iterators and concatenate |
| `Filter(pred)` / `FilterMap(func)` | keep / transform-and-keep |
| `Enumerate()` | yield `(index, element)` tuples |
| `StepBy(n)` / `Skip(n)` | every n-th / drop the first n |
| `Chain(other)` / `Zip(other)` | concatenate / pair up |
| `Intersperse(sep)` | insert a separator between elements |

| Consumer | Result |
|---|---|
| `CollectList()` | a new `T[]` |
| `CollectUnorderedMap()` | a map, from an iterator of pairs |
| `Count()` | number of elements |
| `Fold(initial, func)` / `Reduce(func)` | accumulate |
| `Find(pred)` / `FindMap(func)` / `Last()` / `Nth(n)` | single element (optional) |

```capl2
var someList = [1, 4, 2, 5, 8, 7];
for (var elemAndIndex : someList.Iterator().Enumerate().Filter(((int, int) x) => x[1] % 2 == 0)) {
  Write("Element {elemAndIndex[1]} has index {elemAndIndex[0]}.");
}

var text = someMap.Values().Intersperse(", ").Fold(StringBuilder(),
  (StringBuilder sb, String s) => { sb.Append(s); return sb; });
```

Closure parameter types can usually be omitted when the closure is written directly at the call site: `myList.Find(a => a == value)`. See `classes-and-interfaces.md`.

## Common Mistakes

### Confusing the list, array and map type syntaxes

```capl2
// WRONG
int[10] dynamic = [];        // [10] means a fixed array of 10, not a capacity hint
int[] fixedSize = [1, 2, 3]; // intended a fixed array
String[Languages] m;         // this is a map, not an array of Languages
```

```capl2
// RIGHT
int[] dynamic = [];                       // variable-length list
int[3] fixedSize = [1, 2, 3];             // fixed array
String[Languages] greetings = [...];      // map: value type first, key in brackets
```

`T[]` is a list, `T[N]` a fixed array, `T[:]` a slice and `V[K]` a map — four different types that differ only in what stands between the brackets.

### Using `[0, 10]` instead of `[0; 10]` for a repeat initializer

```capl2
// WRONG — a two-element list
int[] zeros = [0, 10];
```

```capl2
// RIGHT — ten zeros
int[] zeros = [0; 10];
```

The repeat initializer is separated by a semicolon; a comma builds a literal element list.

### Expecting an array assignment to alias

```capl2
// WRONG — arrays are value types
int32[3] a = [1, 2, 3];
var b = a;
b[0] = 9;                    // a[0] is still 1
```

```capl2
// RIGHT — use a list (reference type) or a slice to share
int[] a = [1, 2, 3];
var b = a;
b[0] = 9;                    // a[0] is 9
```

Arrays copy on assignment; lists share and reference-count. Choose the container by the semantics you need, not only by whether the size is fixed.

### Declaring a slice variable


```capl2
// RIGHT
var view = myArray[1:3];              // local view; source must outlive view
void Process(int[:] view) { /* ... */ }
Process(myList[1:3]);
```

`T[:]` exists so functions can accept both lists and arrays without copying. Use `var` for a local slice view; the explicit `T[:]` spelling is not a storage type.

### Indexing a map with a key that may not exist

```capl2
// WRONG — aborts when the key is absent
var v = someMap[key];
```

```capl2
// RIGHT
if (someMap.Find(key) is String v) { Write(v); }
```

The subscript operator assumes the key exists; `Find` returns an optional and lets you handle the missing case.

### Using `Insert` to update an existing map entry

```capl2
// WRONG — Insert is a no-op when the key is already present
if (counts.Find(id) is uint64 count) {
    counts.Insert(id, count + 1);        // value stays at its first value
}
```

```capl2
// RIGHT — subscript assignment overwrites
if (counts.Find(id) is uint64 count) {
    counts[id] = count + 1;
}
```

`Insert(key, val)` is *insert-if-absent*: on a key that already exists it leaves the stored value untouched and reports nothing. A counter written with `Insert` therefore sticks at the value it was first given — the classic symptom is every entry ending up at `1`. Use `map[key] = value` to overwrite, `Insert` only when you know the key is new, and `FindOrInsert(key, val)` when you want the existing value back or a default installed in one step.

### Relying on the iteration order of `V[K]`

```capl2
// WRONG — unordered map, order is undefined
for (var key : someMap.Keys()) { WriteInOrder(key); }
```

```capl2
// RIGHT
OrderedMap<int, String> someMap = [...];
for (var key : someMap.Keys()) { WriteInOrder(key); }
```

`V[K]` is a hash map optimized for lookup speed; use `OrderedMap` whenever iteration order is part of the requirement.
