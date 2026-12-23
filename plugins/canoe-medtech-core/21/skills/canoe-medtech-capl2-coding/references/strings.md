# Strings

`String` is a built-in, **immutable**, **UTF-8** type. CAPL 2 supports `char[]` (`char` is `char32`), but `String` and `StringBuilder` are normally the better choice; there is no `strncpy` or `%s`. This file OWNS string literals, interpolation and formatting, `StringBuilder`, iterators and substrings, encoding conversion, and parsing. Passing strings across the CAPL 1 boundary is summarized here and detailed in `interop.md`.

## Properties of `String`

- **Immutable.** Every "modifying" operation returns a *new* `String`. Be aware of that in performance-critical code.
- **Shared content.** Copies and substrings reuse the original buffer; the memory is reference-counted. `s1[:pos]` does not copy.
- **UTF-8 internally.** You therefore **cannot index characters**: `s[3]` is not available. Use iterators (below) or convert to a byte list.

```capl2
String s1 = "Hello, World!";
String s2 = s1[:s1.Iterator() + 5];    // "Hello" — shares s1's memory
String s3 = s1.Replace('e', 'a');      // "Hallo, World!" — new object, s1 unchanged
```

## Literals

```capl2
var s1 = "Hello, World!";
var s2 = "Line 1\nLine 2";              // escape sequences
var s3 = "Line1
Line2";                                 // literals may span lines; the break is included
var s4 = "\"Hello\\World\"";            // escaped quote and backslash
var s5 = "Value is {1 + 2}";            // interpolation
var s6 = r"..\A\Windows\Path";          // raw literal: no escapes, no interpolation
```

Inside a normal literal, `"`, `\`, `{` and `}` must be escaped with a backslash. A **raw** literal (`r"..."`) disables escape sequences and interpolation — ideal for Windows paths — but a quote still needs escaping.

Concatenate with `+`, or with the `Concat` / `Join` methods.

## Interpolation and formatting

Put an expression in braces. No prefix is required (unlike C# `$"..."`). Any type implementing `IPrintable` (i.e. having `ToString()`) can be interpolated, including your own types.

```capl2
class MyClass : IPrintable {
  public String ToString() { return "MyClass"; }
}

on start {
  var v = 3;
  Write("v is {v}, doubled {v * 2}, object {MyClass()}");
}
```

An **optional** interpolates as its contained value, or as `null` when empty — no manual unwrapping needed.

### Format specifiers

Written after a colon: `{value:spec}`.

| Spec | Effect | Example |
|---|---|---|
| `X` / `x` | hexadecimal, upper / lower case | `"{63:X}"` → `3F` |
| `o` | octal | `"{42u8:o}"` → `52` |
| `b` | binary | `"{5:b}"` → `101` |
| `.n` | `n` digits after the decimal point | `"{1.234567:.3}"` → `1.235` |
| `.nE` / `.ne` | exponential, `n` decimals, upper / lower `e` | `"{123456.78:.2E}"` → `1.23E+05` |
| `<n` | left-aligned, padded to `n` characters | `"{12:<5}"` → `12␣␣␣` |
| `>n` | right-aligned, padded to `n` characters | `"{12:>5}"` → `␣␣␣12` |
| `c<n` / `c>n` | pad with the character `c` | `"{12:*>5}"` → `***12` |

Combine them: `"{12:>4X}"` → `␣␣␣C`.

## Building strings efficiently

Repeated concatenation allocates a new buffer each time. Use `StringBuilder` with a reserved capacity.

```capl2
var builder = StringBuilder(50);
builder.Append("Hello");
builder.Append(", ");
builder.Append(["World", "!"]);        // lists of strings work too
Write(builder.ToString());             // "Hello, World!"
```

`ToString()` copies the internal buffer, so the builder can be reused for the next round.

## Positions, substrings and iteration

Positions are **iterators**, not indices. Moving an iterator walks characters, which takes linear time in the number of characters moved — so avoid building loops that repeatedly move an iterator far from where it already is.

```capl2
on start {
  String s1 = "Grüße aus Stuttgart (D)";
  var pos = s1.Find("Stuttgart")!;         // StringIterator? -> unwrap
  String s2 = s1.Substring(pos);           // "Stuttgart (D)"
  var endPos = pos + "Stuttgart".CharCount();
  String s3 = s1.Substring(pos, endPos);   // "Stuttgart"
  String s4 = s1[pos:endPos];              // slicing operator: same as Substring
}
```

To reach a position near the end, use a **reverse iterator** rather than walking forward:

```capl2
var s = "Hello, World?";
s = s[:StringIterator(s.ReverseIterator())];   // drop the last character
Write(s + "!");
```

### Common `String` methods

| Method | Purpose |
|---|---|
| `CharCount()` / `ByteCount()` | number of characters / of UTF-8 bytes |
| `Concat(String)` / `Join(String[])` | concatenate; `Join` uses `this` as separator |
| `Contains`, `StartsWith`, `EndsWith`, `Count` | search predicates and occurrence counting |
| `Replace(char, char)` / `Replace(String, String)` | replace all occurrences (returns a new string) |
| `Repeat(int64)`, `Truncate(int64)`, `Pad(char, bool, uint64)` | build and size strings |
| `Insert(pos, String)` / `Remove(start, end?)` | insert/remove at an iterator position |
| `Trim()` / `TrimStart()` / `TrimEnd()` | strip whitespace (returns a shared substring) |
| `Find(char\|String\|predicate, start?)` | first match → `StringIterator?` |
| `ReverseFind(char\|predicate, start?)` | last match → `StringIterator?` |
| `Substring(start, end?)` | substring between two iterators |
| `Split(char\|String\|predicate)` | iterator over the separated substrings |

```capl2
var s = "a:bb:ccc:d";
for (var part : s.Split(':')) {
  Write(part);
}
```

## Encodings

Internally always UTF-8. To exchange bytes in another encoding, use `Encode` / `String.Decode` with a `Codepage`:

```capl2
on start {
    String s1 = "Grüße";
    uint8[] latin1 = s1.Encode(Codepage.LATIN1);
    String s2 = String.Decode(latin1, Codepage.LATIN1);
}
```

Decoding invalid bytes throws `InvalidEncodingException`.

## Parsing

```capl2
var x = int32.Parse("42");            // x is int32
var y = "42".Parse<int32>();          // equivalent
var z = double.Parse("1.2345");

var nr = try? int.Parse(myString);    // ParseException -> null
if (nr != null) { /* ... */ }
```

`Parse` throws `ParseException` on failure; `try?` converts that into an optional (see `error-handling.md`). Custom types become parsable by implementing `IParsable` — typically through an `extend` block (see `classes-and-interfaces.md`).

## Strings across the CAPL 1 boundary

CAPL 1 has no `String`, only `char[]`, and does not mark parameters as `in`/`out`.

| Situation | What to pass |
|---|---|
| CAPL 1 function does **not** modify the parameter | pass the `String` directly; add `in` to silence the warning for non-literal values |
| CAPL 1 function **writes** into the parameter | pass a `StringBuilder` with enough reserved space, then call `ToString()` |

```capl2
// CAPL 1: void MyFunction(char param[]) — reads only
String s = "SomeString";
MyFunction(in s);

// CAPL 1: void MyFunction(char param[]) — writes into param
var builder = StringBuilder(20);
MyFunction(builder);
Write("Result: '{builder}'");
```

Literal arguments never warn, because modifying a literal would be meaningless. Full interop rules: `interop.md`.

## Common Mistakes

### Indexing a string by position

```capl2
// WRONG — UTF-8 strings have no character index
var c = s[3];
```

```capl2
// RIGHT — use an iterator
var it = s.Iterator() + 3;
var c = it.Current();
```

Indices would be ambiguous (bytes or characters?) and would hide a linear-time walk; CAPL 2 therefore only offers iterators.

### Using a printf-style format string

```capl2
// WRONG — CAPL 1 style
Write("Speed is %d km/h", speed);
```

```capl2
// RIGHT — interpolation
Write("Speed is {speed} km/h");
```

`Write` takes a single `String`; formatting happens inside the literal.

### Forgetting to escape a brace or a backslash

```capl2
// WRONG — { starts an interpolation, \ starts an escape sequence
Write("A JSON object: {"a": 1}");
Write("Path: C:\Temp");
```

```capl2
// RIGHT
Write("A JSON object: \{\"a\": 1\}");
Write(r"Path: C:\Temp");                 // raw literal is easier for paths
```

Inside a normal literal, `{`, `}`, `"` and `\` are all metacharacters; a raw literal (`r"..."`) removes the escaping burden for paths.

### Concatenating in a loop instead of using `StringBuilder`

```capl2
// WRONG — allocates a new string per iteration
String result = "";
for (var part : parts) { result = result + part; }
```

```capl2
// RIGHT
var builder = StringBuilder(256);
for (var part : parts) { builder.Append(part); }
var result = builder.ToString();
```

Strings are immutable, so each `+` copies the accumulated content; `StringBuilder` reserves once and appends in place.

### Passing a mutable `String` to a CAPL 1 out-parameter

```capl2
// WRONG — a String is immutable and cannot receive output
String buffer = "";
CAPL1::FillBuffer(buffer);
```

```capl2
// RIGHT
var buffer = StringBuilder(64);
CAPL1::FillBuffer(buffer);
Write(buffer.ToString());
```

A CAPL 1 function writing into a `char[]` needs reserved, mutable memory — that is exactly what `StringBuilder` provides.
