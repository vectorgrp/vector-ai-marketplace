# Data Types Reference

## Scalar types

| Type | Size | Signed? | Range |
|---|---|---|---|
| `char` | 1 byte | signed | -128 to 127 |
| `byte` | 1 byte | unsigned | 0 to 255 |
| `int` | 2 bytes | signed | -32 768 to 32 767 |
| `word` | 2 bytes | unsigned | 0 to 65 535 |
| `long` | 4 bytes | signed | -2 147 483 648 to 2 147 483 647 |
| `dword` | 4 bytes | unsigned | 0 to 4 294 967 295 |
| `int64` | 8 bytes | signed | -9.2e18 to 9.2e18 |
| `qword` | 8 bytes | unsigned | 0 to 1.8e19 |
| `float` / `double` | 8 bytes | IEEE 754 | approximately +/-1.7e308 |

Notes:
- `float` and `double` are **synonyms**; both are 8-byte IEEE doubles. There's no 32-bit float in CAPL.
- There is no `unsigned` keyword. The unsigned partner of `int` is `word`, of `long` is `dword`, of `int64` is `qword`. (`unsigned` and `static` are not CAPL keywords -- using either is a compile error.)
- `char` is **signed** 1-byte (like `int8` elsewhere).

## enum and struct declarations

Declare the TYPE in the `variables {}` section (Source: Struct Byte Access -> Structures):

```capl
variables
{
  // enum type -- members take ascending ints from 0 (Off=0, Slow=1, Fast=2)
  enum WiperState { Off, Slow, Fast };

  struct Point { long x; long y; } gOrigin;   // type + one instance
  enum WiperState gState;                      // assign value in a handler, not here
}

on key 'a'
{
  struct Point p;           // locals first, as always
  gState  = Fast;           // an enum member is just a named int
  p.x = 3;  p.y = 4;
  memcpy(gOrigin, p);       // whole-struct copy -- plain `=` does NOT copy structs
  write("state=%d x=%d", gState, gOrigin.x);
}
```

Notes:
- Members may carry explicit values: `enum ErrCode { Ok = 0, Warn = 10, Fail = 20 };` (TYPE declaration only; don't initialize a global enum variable to a member in `variables {}` -- assign it in a handler).
- Struct members use `.` (never `->`). A whole struct does **not** copy with `=` (`gOrigin = p;` -> compiler `operand types are incompatible`); use `memcpy(dest, src)` when both are the same struct type, or copy member-by-member. To return a struct from a function, use a by-reference out-parameter (see `functions-and-parameters.md`).

## Type conversion (canonical)

CAPL **has** a working C-style `(type)expr` cast for scalar/numeric types: `(byte)n`, `(dword)n`, `(char)n`, `(int)f`, `(long)f`, `(float)n`, `(int64)dw`, `(qword)i64` all compile (the CANoe help even says "cast the result to `qword`" for `sysGetVariableLongLong`). A cast **truncates / reinterprets the numeric value** -- it does NOT apply a signal's factor/offset. So pick the conversion by what the value *is*:

| Conversion | Use | Not |
|---|---|---|
| scalar -> scalar (widen/narrow/reinterpret) | plain assignment `b = n;` or a `(type)` cast `b = (byte)n;` | -- |
| signal physical <-> wire-integer | `.phys` / `.raw` / `.raw64` selector, or `getSignal`/`GetRawSignal` | a bare `(type)` cast (loses factor/offset) |
| sysvar value | `sysGetVariable<Type>` / `sysSetVariable<Type>` or the `@sysvar::Ns::Var` form | `.raw`/`.phys` (no such sysvar selector) |
| Distributed-Object member | `$obj.member` (raw) / `$obj.member.phys` (physical) | `.raw`/`.raw64` (not documented for DO members) |

For a **physical** value, never cast -- the cast drops the factor/offset; use `.phys` or the typed helper.

```capl
on key 'n'
{
  long  n = 300;
  byte  b;
  float f;
  // Plain scalars: assignment converts (widen/narrow); a (type) cast does the same explicitly.
  b = n;            // long -> byte (keeps the low 8 bits)
  f = n;            // integer -> float (the 8-byte double)
  b = (byte)  n;    // explicit narrow -- valid CAPL
  f = (float) n;
  write("%u %f", b, f);
}
```

```capl
// requires: DBC defining message EngineData with signal EngSpeed
on message EngineData
{
  long  rawRpm;
  float physRpm;
  // The bare message-instance member is raw; use .phys for the scaled value. A cast changes type, not scaling.
  // Example: With factor=0.5 and offset=-40, raw 100 gives physical 10.
  rawRpm  = this.EngSpeed;        // raw value: 100
  physRpm = this.EngSpeed.phys;   // scaled value: 10; (float)this.EngSpeed would still be 100
  write("raw=%d phys=%f", rawRpm, physRpm);
}
```

- `$`-access to a **database signal**: bare `$Signal` is the **physical** value; `$Signal.raw` is the wire integer, `$Signal.raw64` a 64-bit raw value. On a **message instance** (`msg.Sig`, `this.Sig`) it is the opposite: the bare member is **raw** and `.phys` is physical; `.raw` does not compile there ("Invalid expression"). Assigning a float to a bare instance member silently truncates it to a raw integer. Sysvars use `@`/`sysGetVariable*` (no `.raw`/`.phys` selector); DO members use `$obj.member` / `$obj.member.phys`.
- Typed helpers return the right type: `sysGetVariableFloat` / `...Long` / `...LongLong` (sysvars), `getSignal` (returns `float`) / `GetRawSignal` (signals). Match the target variable to the helper's return type -- assigning a `float` result into a `long` without a cast is a type mismatch. See `messages-and-signals.md`, `system-variables.md`.

## Object / class types

Most common classes you'll interact with:

| Class | Purpose |
|---|---|
| `diagRequest` | A diagnostic request to an ECU |
| `diagResponse` | A response to a diagnostic request |
| `File` | File I/O (read/write) |
| `timer` / `msTimer` | Seconds / millisecond timers |
| `TcpSocket` | TCP network communication |
| `UdpSocket` | UDP network communication |

Call methods with `.`. Declare the object in `variables {}` (or a function), call its methods in a handler -- never at file scope (top-level decl + calls = `parse error`):

```capl
// requires: a loaded diagnostic description defining Door.WindowLiftRoughPosition_Write
variables
{
  diagRequest Door.WindowLiftRoughPosition_Write req;
}

on key 'd'
{
  req.SetParameter("WindowLiftRoughPosition", "100,00%");
  req.SendRequest();
}
```

## Message / frame types by bus

| Bus | Type(s) |
|---|---|
| CAN | `message` |
| LIN | `linFrame` |
| FlexRay | `frFrame`, `frPDU` |
| MOST | `mostMessage`, `mostAmsMessage`, `mostRawMessage` |
| Generic PDU | `pdu`, `pg` (parameter group) |
| ARINC 429 | `a429word` |
| AFDX | `a664Message`, `a664Frame` |

For wildcard parameter forms (`linFrame * lf` etc.), see `functions-and-parameters.md`.

## Database (definition) types

These are definitions from the loaded database, not runtime instances. They appear as wildcard parameters in functions that accept "any" message/signal/etc.

| Type | Definition of |
|---|---|
| `dbMsg *` | Any message |
| `dbSig *` | Any signal |
| `dbNode *` | Any node |
| `dbPDU *` | Any PDU |
| `dbFrFrame *` | FlexRay frame |
| `dbFrPdu *` | FlexRay PDU |

## Specialized types

- **Timers**: `timer` (seconds) and `msTimer` (milliseconds). Match to the unit of your delay; the two are not interchangeable.
- **Signals**: Not a data type. Accessed with `$SignalName`; see `messages-and-signals.md`.
- **System variables**: `sysvar *`, `sysvarInt *`, `sysvarLongLong *`, `sysvarFloat *`, `sysvarString *`, `sysvarData *`. See `system-variables.md`.

## Struct byte access

To (de)serialize a payload onto a struct, overlay bytes with `memcpy_n2h(struct dest, byte src[])` / `memcpy_h2n(byte dest[], struct src)`; both also swap byte order (`n2h` = big-endian bytes -> host struct, `h2n` = reverse). (Source: Struct Byte Access topic index.) Bus objects (message / `frPDU` / ...) instead expose `byte(n)`, `word(n)`, `dword(n)`, `qword(n)` payload overlay selectors, indexed byte-wise from 0. See `messages-and-signals.md`.

## Integer literals and print specifiers

Hex literals use the C `0x` form (`0xFF`); decimal otherwise. A `float` literal (`3.14`) is already double-precision. `write` / `snprintf` use C-like specifiers, but the 64-bit length field differs from C. (Source: Write Format Expressions.)

| CAPL type | Specifier | Notes |
|---|---|---|
| `int`, `long`, `int64` | `%d` | signed decimal |
| `byte`, `word`, `dword`, `qword` | `%u` | unsigned decimal |
| `long` / `dword` | `%lx`, `%lX` | hex (length field `l`) |
| `int64` / `qword` | `%I64d` / `%I64u` | length field `I64` (or `ll`); a 64-bit value prints with `%I64d`, NOT `%d` |
| `float` / `double` | `%f`, `%e`, `%g` | |
| `char` / `char[]` | `%c` / `%s` | single char (`%d` prints its code) / string |

For the full flags/width/precision table and string details, see `special-features.md` and `strings-and-arrays.md`.

## Common Mistakes

### Using `unsigned` keyword
```capl
// WRONG
unsigned int counter;
```
```capl
// RIGHT
word counter;
```
CAPL has no `unsigned` modifier. Use the dedicated unsigned type instead: `word` for 16-bit, `dword` for 32-bit, `qword` for 64-bit.

### Assuming `float` is 32-bit
```capl
// WRONG — expecting single-precision (32-bit) behaviour
float ratio = 1.0 / 3.0;  // assumed to lose precision like a C float
```
```capl
// RIGHT — treat it as a full 64-bit double
double ratio = 1.0 / 3.0;
```
`float` and `double` are identical 8-byte IEEE 754 doubles in CAPL; there is no 32-bit float type.

### Signed overflow with `char` used as a byte counter
```capl
// WRONG — char wraps at 127, not 255
char count;
count = 200;  // stores as -56 due to signed overflow
```
```capl
// RIGHT
byte count;
count = 200;  // stores 200 correctly
```
`char` is a signed 8-bit type (-128..127). Use `byte` when you need an unsigned 8-bit value (0..255).

### Mixing `timer` and `msTimer` units
```capl
// WRONG — setTimer expects seconds for timer, but 500 is likely intended as milliseconds
timer t;
setTimer(t, 500);  // fires after 500 seconds
```
```capl
// RIGHT
msTimer t;
setTimer(t, 500);  // fires after 500 milliseconds
```
`timer` counts in whole seconds; `msTimer` counts in milliseconds. Choose the type that matches the unit of your delay and the two are not interchangeable.

### Using `int` when a raw CAN byte value can exceed 32 767
```capl
// WRONG — int overflows for values above 32767
int rawVal;
rawVal = this.byte(0) << 8 | this.byte(1);  // can reach 65535, wraps to negative
```
```capl
// RIGHT
word rawVal;
rawVal = this.byte(0) << 8 | this.byte(1);
```
`int` is a signed 16-bit type and overflows at 32 767. Use `word` (unsigned 16-bit, 0..65 535) when combining raw CAN bytes into a 16-bit value.
