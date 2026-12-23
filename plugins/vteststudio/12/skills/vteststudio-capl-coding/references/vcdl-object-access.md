# vCDL Object Access in CAPL

Working with vCDL Distributed Objects from CAPL: type references, connection/subscription management, value reset, attribute access, and object lookup.

## distObjRef

The central type for working with Distributed Objects in CAPL. A `distObjRef` references a Distributed Object instance that implements a specific vCDL interface.

### Type syntax

- `distObjRef *` — Wildcard reference (any Distributed Object)
- `distObjRef <Interface>` — Typed reference to a specific interface (e.g., `distObjRef ::MyNamespace::MyInterface`)
- `distObjRef reverse<<Interface>>` — Reverse-view reference (provider side sees consumer's interface)

### Member access

Use `.` to access interface members:

```capl
distObjRef ::MyNamespace::MyInterface obj;
obj = ::MyNamespace::MyObject;

long value = obj.someField;
obj.anotherField = 42;
```

### Connection and subscription methods

| Method | Purpose |
|---|---|
| `Connect()` | Establish connection to this object |
| `ConnectTo(distObjRef * target)` | Connect this object to another object |
| `Disconnect()` | Disconnect from this object |
| `DisconnectFrom(distObjRef * target)` | Disconnect from target object |
| `IsConnected()` | Check if connected (returns `dword`: 1=connected, 0=not) |
| `IsConnectedTo(distObjRef * target)` | Check if connected to specific target |
| `SubscribeAll()` | Subscribe to all fields/events of this object |
| `UnsubscribeAll()` | Unsubscribe from all fields/events |
| `AnnounceAll()` | Announce availability of this object to consumers |
| `UnannounceAll()` | Stop announcing this object |

### Read-only selectors

| Selector | Type | Description |
|---|---|---|
| `Name` | `char[]` | Object instance name |
| `Path` | `char[]` | Full qualified object path (namespace::name) |
| `IsValid` | `dword` | 1 if valid/accessible, 0 otherwise |
| `AllMembersHaveValidBinding` | `dword` | 1 if all members have valid bindings, 0 otherwise |
| `<MemberName>` | Member type | Access to field/event member of the interface |
| `<EmbeddedObjName>` | `distObjRef <Interface>` | Access to embedded object member |
| `<ReferenceName>` | `distObjReferenceRef <Interface>` | Access to reference member |

**Always check `IsValid` before accessing members:**

```capl
if (obj.IsValid)
{
  write("Object path: %s", obj.Path);
}
```

### Type casting and initialization

```capl
on start
{
  distObjRef reverse<::ExampleNamespace::ExampleInterface> x;
  distObjRef * y[42], z = ExampleNamespace::ExampleObject;

  // Cast to reverse interface
  x = (distObjRef reverse<ExampleInterface>)z;

  // Check validity before use
  if (x.IsValid)
  {
    y[0] = x;
  }

  write("Path: %s", y[0].Path);
}
```

---

## resetDistObjValues(...)

Resets member values of Distributed Objects to their initialization values.

### Forms

| Form | Effect |
|---|---|
| `resetDistObjValues(distObjRef * distObj)` | Reset all members of the specified object |
| `resetDistObjValues(distObjContainerRef * distObjContainer)` | Reset all members of all objects in the container |
| `resetDistObjValues(distObjMember * distObjMember)` | Reset the specified member only |
| `resetDistObjValues(char target[])` | Reset object, container, member, or entire namespace by name |

### String-based form (char target[])

When using the string form, the `target` must be **fully qualified** with all namespace prefixes:

- Object reset: `"MyNamespace::MyObject"`
- Member reset: `"MyNamespace::MyObject.memberName"`
- Namespace reset (including sub-namespaces): `"MyNamespace"`

### Examples

```capl
on key 'a'
{
  distObjRef ::MyNamespace::MyInterface obj;
  obj = ::MyNamespace::MyObject;

  // Reset all members of an object
  resetDistObjValues(obj);
}

on key 'b'
{
  // Reset a specific member
  resetDistObjValues(MyObject.myField);
}

on key 'c'
{
  // Reset by fully qualified name
  resetDistObjValues("MyNamespace::MyObject");
}

on key 'd'
{
  // Reset all objects in a namespace
  resetDistObjValues("MyNamespace");
}
```

---

## getAttribute(...)

Reads an attribute value from an attributable object (such as a Distributed Object).

### Purpose

Attributes provide metadata about objects (e.g., binding status, creation timestamp, serialization info). Use `getAttribute` to access these values programmatically.

### Signature

```capl
long getAttribute(
    <attributable object> object,
    attribute <type> attr,
    <type> * value
);
```

Or the string-based variant:

```capl
long getAttribute(
    <attributable object> object,
    char attribute[],
    <type> * value
);
```

### Supported attribute types

- `int32`, `uint32`, `int64`, `uint64`, `double`, `string`

### Return codes

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Attribute not allowed for object |
| `-1` | Invalid object |
| `-2` | Invalid attribute |
| `-4` | Value has wrong data type (type mismatch) |
| `-5` | String buffer too small (for string attributes) |
| `-6` | String conversion error |

### Common attributes

The `_SystemAttributes` namespace provides predefined attribute names:

- `Binding` — Binding status/information
- `CreationTime` — When the object was created
- `LastModified` — Last modification timestamp

### Examples

```capl
on start
{
  char bindingInfo[256];
  long result;

  // Typed form with predefined attribute
  result = getAttribute(
      ::MyNamespace::MyObject,
      _SystemAttributes::Binding,
      bindingInfo
  );

  if (result == 0)
  {
    write("Binding: %s", bindingInfo);
  }
  else
  {
    write("getAttribute failed with code: %d", result);
  }
}
```

**Typed variant (preferred):**

```capl
char info[100];
getAttribute(MyObject, _SystemAttributes::Binding, info);
```

**String-based variant (if attribute name is dynamic):**

```capl
char info[100];
getAttribute(MyObject, "Binding", info);
```

---

## lookupDistObj(...)

Resolves a Distributed Object by its fully qualified path at runtime.

### Signature

```capl
distObjRef * lookupDistObj(char path[]);
```

### Purpose

Dynamically look up an object when you have its path as a string. Useful for:
- Parameterized object access
- Dynamic binding based on configuration
- Runtime object resolution

### Return value

- Returns a reference to the found object if successful.
- Returns an invalid object reference (`.IsValid == 0`) if the object is not found or the path is malformed.

**Note:** `lookupDistObj` returns user-created objects only, not monitoring objects. Use `lookupMonitoringDistObj` for monitoring objects.

### Fully qualified path requirement

The `path` parameter is the canonical `::`-qualified object path, including the complete namespace hierarchy — a wrong or unqualified string is not a compile error; it just yields an invalid reference at runtime:

```capl
lookupDistObj("MyNamespace::MyObject")           // OK
lookupDistObj("Namespace1::Namespace2::MyObject")   // OK
lookupDistObj("MyObject")                        // WRONG: missing namespace
```

### Type casting for typed references

If you need a typed reference (not `distObjRef *`), cast the result:

```capl
on key 'a'
{
  distObjRef ::MyNamespace::MyInterface obj;

  // Lookup and cast to typed reference
  obj = (distObjRef ::MyNamespace::MyInterface)
        lookupDistObj("MyNamespace::MyObject");

  if (obj.IsValid)
  {
    write("Object found: %s", obj.Path);
  }
}
```

Or use `__type_of` to infer the type:

```capl
distObjRef ::MyNamespace::MyInterface obj;
obj = (__type_of(obj))lookupDistObj("MyNamespace::MyObject");
```

### Example: Dynamic lookup based on configuration

```capl
variables
{
  char configuredObjectPath[100] = "MyNamespace::MyObject";
}

on start
{
  distObjRef * obj;

  obj = lookupDistObj(configuredObjectPath);

  if (obj.IsValid)
  {
    write("Using object: %s", obj.Path);
  }
  else
  {
    write("Object not found: %s", configuredObjectPath);
  }
}
```

### Example: Cast to typed reference

```capl
distObjRef ::MyNamespace::MyInterface x;

// Lookup returns wildcard reference, cast to typed
x = (distObjRef ::MyNamespace::MyInterface)
    lookupDistObj("MyNamespace::MyObject");
```

---

## Best practices

1. **Always validate before access:**
   ```capl
   if (obj.IsValid)
   {
     // Safe to use obj
   }
   ```

2. **Use fully qualified paths:**
   - In `lookupDistObj`: `"Namespace::Object"`
   - In `resetDistObjValues`: `"Namespace::Object.member"`
   - All namespace prefixes required.

3. **Check getAttribute return codes:**
   ```capl
   long result = getAttribute(...);
   if (result != 0)
   {
     write("getAttribute error: %d", result);
   }
   ```

4. **Prefer typed references over wildcards:**
   ```capl
   // Preferred: compile-time type checking
   distObjRef ::MyNamespace::MyInterface obj;

   // Fallback: runtime flexibility
   distObjRef * obj;
   ```

5. **Combine with connection management:**
   ```capl
   if (obj.IsValid)
   {
     obj.Connect();
     obj.SubscribeAll();
   }
   ```

---

## Common Mistakes

### Accessing members without checking IsValid

```capl
// WRONG
distObjRef ::MyNamespace::MyInterface obj;
obj = ::MyNamespace::MyObject;
long value = obj.someField;  // may crash or return garbage if object is invalid
```

```capl
// RIGHT
distObjRef ::MyNamespace::MyInterface obj;
obj = ::MyNamespace::MyObject;
if (obj.IsValid)
{
  long value = obj.someField;
}
```

Always guard member access with `obj.IsValid`. The object may be unresolved at startup or during configuration changes, and accessing members of an invalid reference causes undefined behavior.

### Using unqualified paths in lookupDistObj

```capl
// WRONG
distObjRef * obj = lookupDistObj("MyObject");
```

```capl
// RIGHT
distObjRef * obj = lookupDistObj("MyNamespace::MyObject");
```

`lookupDistObj` requires a fully qualified path including all namespace prefixes. An unqualified name will not be found and returns an invalid reference without a compile-time error.

### Using lookupDistObj for monitoring objects

```capl
// WRONG
distObjRef * obj = lookupDistObj("MyNamespace::MyMonitoringObject");
// obj.IsValid == 0 — monitoring objects are not returned
```

```capl
// RIGHT
distObjRef * obj = lookupMonitoringDistObj("MyNamespace::MyMonitoringObject");
```

`lookupDistObj` only resolves user-created objects. Monitoring objects must be looked up with `lookupMonitoringDistObj`.

### Unqualified path in resetDistObjValues string form

```capl
// WRONG
resetDistObjValues("MyObject");           // missing namespace
resetDistObjValues("MyObject.myField");   // missing namespace
```

```capl
// RIGHT
resetDistObjValues("MyNamespace::MyObject");
resetDistObjValues("MyNamespace::MyObject.myField");
```

The string argument to `resetDistObjValues` must be fully qualified. Passing an unqualified name silently fails to reset anything.

### Ignoring the return code of getAttribute

```capl
// WRONG
char info[100];
getAttribute(::MyNamespace::MyObject, _SystemAttributes::Binding, info);
write("Binding: %s", info);  // info may be uninitialized if call failed
```

```capl
// RIGHT
char info[100];
long result = getAttribute(::MyNamespace::MyObject, _SystemAttributes::Binding, info);
if (result == 0)
{
  write("Binding: %s", info);
}
else
{
  write("getAttribute failed: %d", result);
}
```

`getAttribute` returns non-zero on failure (wrong type, invalid object, buffer too small, etc.). Ignoring the return code means you may use an uninitialized or stale output value.

### Providing too small a buffer for string getAttribute

```capl
// WRONG
char info[16];
getAttribute(::MyNamespace::MyObject, _SystemAttributes::Binding, info);
// returns -5 (buffer too small), info is not filled
```

```capl
// RIGHT
char info[256];
getAttribute(::MyNamespace::MyObject, _SystemAttributes::Binding, info);
```

String attribute values can be longer than a short buffer. If the buffer is too small, `getAttribute` returns `-5` and leaves the output unchanged. Use a sufficiently large buffer (256 bytes is a safe default).

### Casting a wildcard reference without validating first

```capl
// WRONG
distObjRef ::MyNamespace::MyInterface obj;
obj = (distObjRef ::MyNamespace::MyInterface)lookupDistObj("MyNamespace::MyObject");
obj.someField = 1;  // no IsValid check before use
```

```capl
// RIGHT
distObjRef ::MyNamespace::MyInterface obj;
obj = (distObjRef ::MyNamespace::MyInterface)lookupDistObj("MyNamespace::MyObject");
if (obj.IsValid)
{
  obj.someField = 1;
}
```

Casting a wildcard reference to a typed reference does not guarantee the underlying object was found. Always check `IsValid` after the cast before accessing any members.
