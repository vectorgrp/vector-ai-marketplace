# Functions and Parameters

## Basic syntax

```text
returnType functionName(paramType paramName, ...)
{
    // body
}
```

Rules carried over from C / C++:
- A missing result type is interpreted as void.
- An empty parameter list is permitted as in C++.
- Overloading of functions (i.e. multiple functions with the same name but different parameter lists) is possible as in C++.
- A parameter check is performed as in C++.
- User-defined functions cannot return complex types such as structs or arrays. Return scalar values directly; for complex results, pass a caller-provided parameter and fill it inside the function.
- Array parameters must use empty brackets for each dimension, for example `int arr[]` or `int matrix[][]`. Fixed-size array parameters such as `int arr[4]` are invalid.
- Primitive/scalar parameters are passed **by value** by default; use `&` to pass a scalar by reference.
- Complex types such as arrays, associative fields, structs, messages, diagnostic objects, and timers are passed by reference automatically.

```capl
long calculateSum(long a, long b)           { return a + b; }
long calculateSum(long a, long b, long c)   { return a + b + c; }

void processArray(int arr[])
{
    int i;
    for (i = 0; i < elcount(arr); i++) { /* ... */ }
}
```

For complex results such as structs, use an output parameter instead of a return value.
In a complete CAPL file, declare the struct type inside `variables { }`:

```capl
variables
{
    struct ParseResult
    {
        long id;
        long status;
    };
}

void parseResult(byte data[], struct ParseResult result)
{
    result.id = data[0];
    result.status = 0;
}
```

## The two parameter-decoration symbols

| Symbol | Meaning |
|---|---|
| `&` | **By reference**: changes to the parameter affect the caller's variable. Only needed for scalar types; complex types are already by reference. |
| `*` | **Wildcard**: the parameter accepts any instance of that type. This is **not a pointer**; CAPL has no pointers. |

## Parameter type table

### Basic scalars (by value unless `&`)

```text
void f(byte b, word w, dword dw, int i, long l, qword qw, int64 i64);
void f(float f, double d);
void f(char ch);

// By-reference forms:
void f(word& w, int& i, float& f, char& ch);
```

### Collections (automatically by reference)

```text
void f(int matrix[float]);   // associative field
void f(int array[]);          // array parameter, automatically by reference
void f(int matrix[][]);       // multi-dimensional array parameter
void f(struct TCPMessage msg);
void f(enum Colors color);    // enums are by value
```

### Communication objects (wildcards)

```text
void f(message 0x123 msg);        // specific CAN message
void f(message * msg);            // any message (wildcard)
void f(pdu * p, pg * page);
void f(linFrame * lf, frFrame * ff, frPDU * fp);

void f(signal * sig);
void f(serviceSignalString * sss);

void f(sysvarInt * sv, sysvarFloat * svf);
void f(sysvarString * svs, sysvarData * svd);
```

### Database definitions (wildcard only)

These represent definitions from the loaded database, not live runtime instances:

```text
void f(dbMsg * msgDef);
void f(dbSig * sigDef);
void f(dbNode * nodeDef);
void f(dbPDU * pduDef);
void f(dbFrFrame * frFrameDef);
void f(dbFrPdu * frPduDef);
```

### Specialized

```text
void f(timer t, mstimer mt);
void f(diagRequest * req, diagResponse * resp);
void f(frConfiguration frConf);
void f(callContext * ctx);   // generic call-context handle; bare `callContext ctx` is a parse error
```

### The `callContext` parameter (Distributed Objects / vCDL methods)

A `callContext` holds the data of one function call (its parameter values plus selectors `Result`, `State`, `ReqID`). As a parameter the type is written `callContext <Method>` -- the method name fixes which call's data it carries -- and it is mainly the single parameter of an async-call callback or `delegate`. Doc: `callContext`, `distObjMethodRef::CallAsync`. See vcdl-methods.md for invoking methods and passing the callback.

```text
// requires: a loaded vCDL namespace defining MirrorAdjustment.Adjust
void onAdjustDone(callContext MirrorAdjustment.Adjust cco);   // body reads cco.Result
//   .CallAsync(x, delegate (callContext MirrorAdjustment.Adjust cco) { write("%d", cco.Result); });
```

## Pass-by-value (default for scalar types)

The function receives a *copy* of the variable's value. Modifications inside the function affect only the local copy. The original variable in the calling code remains unchanged.

```capl
variables {
    int originalValue = 10;
}

void processValue(int val) {
    val = val * 2; // Modifies only the local copy 'val'
    write("Inside function: val = %d", val);
}

on start {
    processValue(originalValue);
    write("Outside function: originalValue = %d", originalValue);
    // Output:
    // Inside function: val = 20
    // Outside function: originalValue = 10
}
```

## Pass-by-reference (automatic for complex types)

Complex types (arrays, structs, messages, diagnostic objects, timers) are passed by reference automatically. Modifications inside the function directly affect the original in the calling code.

```capl
// requires: CAN database/channel context for the message 0x100 instance
variables {
    message 0x100 myMsg;
}

void modifyMessage(message 0x100 msg) {
    msg.dlc = 4;        // Modifies the original message
    msg.byte(0) = 0xFF; // Modifies the original message
}

on start {
    myMsg.dlc = 8;
    myMsg.byte(0) = 0xAA;
    write("Before function: DLC=%d, Byte0=0x%X", myMsg.dlc, myMsg.byte(0));
    modifyMessage(myMsg);
    write("After function: DLC=%d, Byte0=0x%X", myMsg.dlc, myMsg.byte(0));
    // Output:
    // Before function: DLC=8, Byte0=0xAA
    // After function: DLC=4, Byte0=0xFF
}
```

## Explicit pass-by-reference using `&` (for scalar types)

Add `&` before the parameter name in the function definition to pass a scalar type by reference:

```capl
variables { long myCounter = 5; }

void incrementCounter(long& counterRef)
{
    counterRef = counterRef + 1;
}

on start
{
    write("Before function: myCounter = %d", myCounter);
    incrementCounter(myCounter);
    write("After function: myCounter = %d", myCounter);
    // Output:
    // Before function: myCounter = 5
    // After function: myCounter = 6
}
```

## Other usage examples

Declaration-and-call mechanics (illustrative; `message *` / `dbSig *` need DB context, and the helper functions are placeholders):

```text
void processData(int id, float& result, message * msg, struct Config cfg)
{
    result = calculateValue(id);     // '&' means the caller sees the new value
    process_message(msg);            // pass 'msg' without the '*'; it was only the wildcard marker in the declaration
}

void setupSignal(dbSig * sigDef, float value)
{
    // configure based on any signal definition
}
```

## Overload resolution and `this`

Overloads (see the `calculateSum` pair above) are resolved by the argument list: the count and types of the arguments at the call site select which definition runs (as in C++). The return type alone never disambiguates.

`this` is not a parameter you declare; it is the implicit object of the running event handler, and its type follows the event: in `on message <m>` it is that message, in `on signal <s>` that signal. In **object-specific** Distributed Objects handlers (`on fct_*`, `on transmit_call`, `on transmit_return`) `this` IS the call's `callContext` (e.g. `this.x`, `this.Result`). For the **wildcard** `any_*` family (`on any_fct_called`, `on transmit_any_call`, ...) `this` is the event, not the context: read the call context via `this.context` (`callContext <T>`) and the calling object via `this.object` (`distObjRef <T>`). Valid only inside a handler. Doc: `on transmit_call`, `on any_fct_called`, `callContext`.

```capl
on message 0x100
{
    write("DLC = %d", this.dlc);   // 'this' is the received message
}
```

Two illegal parameter/return forms (see also the [Common Mistakes section](#common-mistakes) below). The two WRONG lines below are
**intentional anti-patterns and do NOT compile** (parse error / invalid return type); only the
CORRECT form is valid CAPL:

```capl
void fill(int buf[10]) { }   // WRONG -- fixed-size array param; use empty []: int buf[]
struct ParseResult parse(byte data[]) { }   // WRONG -- cannot return a struct/array
// CORRECT: fill a caller-provided struct param by reference instead
void parse(byte data[], struct ParseResult result) { result.id = data[0]; }
```

## Common Mistakes

### Pointer arithmetic and address-of operator

```capl
// WRONG: CAPL has no pointers and no address-of operator
mbsubstr_cpy(temp + index, anotherString, 0, -1);
mbsubstr_cpy(&temp[index], anotherString, 0, -1);
myString++;
```

```capl
// RIGHT: pass the offset as a dedicated parameter (check the function's help doc for its exact signature)
mbsubstr_cpy(temp, anotherString, index, -1);
```

CAPL has no pointers and no `&` address-of operator in expressions. When `&` appears in a function signature it means "pass by reference," not "take the address." If a built-in function needs an offset, it accepts the offset as its own explicit parameter.

### Confusing `&` (by-reference) with a pointer or address

```capl
// WRONG: treating & as a pointer dereference / C-style address
void fill(long* buf, long count) { ... }   // '*' here is NOT a pointer, it is the wildcard marker
long addr = &myVar;                         // illegal — & cannot appear on the right-hand side
```

```capl
// RIGHT: use & only in the parameter list to request call-by-reference for scalars
void fill(long& buf, long count) { ... }
```

In a function parameter list `*` means "wildcard — accept any instance of this type" (e.g. `message * msg`). It is never a C pointer. `&` is only valid as a parameter decoration; it cannot appear in an expression.

### Passing a fixed-size array dimension in a parameter

```capl
// WRONG: fixed-size array parameter
void processArray(int arr[4]) { ... }
```

```capl
// RIGHT: omit the size; use elcount() inside the function to query the length
void processArray(int arr[]) { ... }
```

Array parameters must use empty brackets for every dimension. Fixed-size decorations such as `[4]` are a compile error.

### Expecting a return value for complex types

```capl
// WRONG: trying to return a struct directly
struct ParseResult parseData(byte data[]) {
    struct ParseResult r;
    r.id = data[0];
    return r;   // compile error — user-defined functions cannot return complex types
}
```

```capl
// RIGHT: pass the struct as an output parameter (complex types are automatically by reference)
void parseData(byte data[], struct ParseResult result) {
    result.id = data[0];
}
```

User-defined functions can only return scalar types. For structs, arrays, or other complex results, declare an output parameter and fill it inside the function.
