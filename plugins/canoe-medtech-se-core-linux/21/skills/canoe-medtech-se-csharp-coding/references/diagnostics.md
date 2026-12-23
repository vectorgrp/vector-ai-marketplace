# diagnostics.md

Diagnostics functionality lives in `Vector.CANoe.TFS`:

```csharp
using Vector.CANoe.TFS;   // Diagnostics
```

**Version:**
- .NET 4.x Test Units: from CANoe 8.1 SP2
- .NET 8+ Test Units: from CANoe 19.0

---

## How to Search

| Task | Suggested search terms |
|---|---|
| Collect ECU diagnostic information | `"Diagnostics CollectEcuInformation"` |
| UDS / OBD diagnostic access | `"diagnostic service request CANoe .NET"` |
| Diagnostic class configuration | `"diagnostic class CANoe configuration"` |

---

## Diagnostics Class

`Diagnostics` is a static class with a single method for collecting ECU diagnostic information into the test report.

### CollectEcuInformation

Sends diagnostic requests and writes the responses to the report file. Considers all requests below a diagnostic class that have constant parameters only.

```csharp
Diagnostics.CollectEcuInformation(/* diagnostic class */);
```

Search the docs for the exact signature and parameter type: `"Diagnostics CollectEcuInformation"`.

**Typical use:** call at the start of the test run — for example from a test fixture's `dotnet-preparation` — to capture the ECU's current diagnostic state (software version, ECU identification, etc.) into the report before tests begin.

```csharp
public override void Main()
{
    // Capture ECU info at test start
    Diagnostics.CollectEcuInformation(/* diagnostic class */);

    // Run test cases
    TCCheckSpeed();
    TCCheckLights();
}
```

---

## Cross-Cutting Rules

### Diagnostic class must have constant parameters only
`CollectEcuInformation` only processes requests below a diagnostic class that have constant parameters. Requests with variable parameters are not included.

### Available from CANoe 8.1 SP2 in Test Units
Not available in earlier versions.

### Diagnostic access beyond `CollectEcuInformation`
For sending individual diagnostic requests, reading DTC lists, or full UDS service access, the CANoe diagnostics API extends beyond the `Diagnostics` class. Search the docs: `"diagnostic service request .NET"` or `"UDS diagnostic CANoe C#"`.

---

### Not available on Linux SE

Do not generate `Diagnostics` API calls (`CollectEcuInformation` or any other diagnostic-request access) when targeting Linux CANoe Server Edition — the diagnostics API is not available there.

## Common Mistakes

**1. Calling `CollectEcuInformation` inside a test case**
It is most useful at the beginning of `Main()` before any test cases run, to capture baseline ECU state in the report.

**2. Expecting all diagnostic requests to be collected**
Only requests with constant parameters are included. Variable-parameter requests are skipped silently.
