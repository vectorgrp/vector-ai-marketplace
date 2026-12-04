# Test Functions Reference

CAPL test functions split into two categories: **Distributed Objects (vCDL) test wait functions** and **general test verdict/reporting functions**.

## Distributed Objects Test Wait Functions

Use these in test modules (Test Feature Set) to synchronize on vCDL data updates, method calls, and property changes.

### TestWaitForUpdate

**Signature:**
```capl
long TestWaitForUpdate(valueHandle * value, dword timeoutMs);
```

**Description:**

Waits for the next UPDATE of a valueHandle. An update means a new value was received or transmitted, regardless of whether the value actually changed.

Internally equivalent to:
```capl
TestWaitForUpdateCountGreater(value, value.GetUpdateCount(), timeoutMs)
```

**Important:**
- Only updates that occur *after* the function call are considered.
- Earlier updates are ignored.

**Typical value handles:**
- `distObjDataRef`
- `distObjEventRef`
- `distObjFieldRef`
- `monitoringDistObj*`

**Return values:**
- `1` — Update occurred
- `0` — Timeout reached
- `-1` — General error (function unavailable)
- `-2` — Constraint violation abort

**Example:**
```capl
long ret;
consumedEventRef * evt;

TestStep("Setup", "Get reference to consumed DO event");
evt = lookupConsumedEvent("MyNamespace::MyObject.myEvent");

TestStep("Action", "Wait for DO event update");
ret = TestWaitForUpdate(evt, 200);

if (ret == 1)
  TestStepPass("Result", "DO event update received");
else
  TestStepFail("Result", "No update received (ret=%d)", ret);
```

---

### TestWaitForUpdateFlag

**Signature:**
```capl
long TestWaitForUpdateFlag(valueHandle * value, dword timeoutMs);
```

**Description:**

Waits for the internal UPDATE flag of a valueHandle to be set.

**Difference from TestWaitForUpdate:**
- Update flag remains set until explicitly cleared.
- More robust for cyclic updates and rapid successive updates.

**Recommendation:**

Prefer this when there is no guarantee that exactly one single update will occur.

**Return values:**
- Identical to `TestWaitForUpdate`.

**Example:**
```capl
long ret;
distObjDataRef * data;

data = lookupConsumedData("MyNamespace::MyObject.myData");

TestStep("Action", "Wait for set update flag");
ret = TestWaitForUpdateFlag(data, 300);

if (ret == 1)
  TestStepPass("Result", "Update flag detected");
else
  TestStepFail("Result", "Update flag not detected (ret=%d)", ret);
```

---

### TestWaitForChange

**Signature:**
```capl
long TestWaitForChange(valueHandle * value, dword timeoutMs);
```

**Description:**

Waits for an actual VALUE CHANGE of a valueHandle.

**Distinction:**
- Update ≠ Change
- A change occurs only when the value itself changes.

**Prerequisite for Distributed Objects:**
- The `[EnableChangeInfo]` attribute must be enabled.

**Return values:**
- Same as `TestWaitForUpdate`.

**Example:**
```capl
long ret;
distObjDataRef * data;

data = lookupConsumedData("MyNamespace::MyObject.myData");

TestStep("Action", "Wait for value change");
ret = TestWaitForChange(data, 500);

if (ret == 1)
  TestStepPass("Result", "Value change detected");
else
  TestStepFail("Result", "No value change (ret=%d)", ret);
```

---

### TestWaitForChangeFlag

**Signature:**
```capl
long TestWaitForChangeFlag(valueHandle * value, dword timeoutMs);
```

**Description:**

Flag-based variant of `TestWaitForChange`.

**Advantages:**
- More robust with multiple value changes.
- Flag remains set until it is deleted.

**Return values:**
- Same as `TestWaitForUpdate`.

**Example:**
```capl
long ret;
distObjFieldRef * field;

field = lookupConsumedField("MyNamespace::MyObject.myField");

TestStep("Action", "Wait for change flag");
ret = TestWaitForChangeFlag(field, 400);

if (ret == 1)
  TestStepPass("Result", "Change flag detected");
else
  TestStepFail("Result", "Change flag not detected (ret=%d)", ret);
```

---

### TestWaitForUpdateCountGreater

**Signature:**
```capl
long TestWaitForUpdateCountGreater(
    valueHandle * value,
    dword referenceCount,
    dword timeoutMs
);
```

**Description:**

Waits until the internal update counter of a valueHandle is greater than a reference value.

This function is the foundation for `TestWaitForUpdate`.

**Return values:**
- Same as `TestWaitForUpdate`.

**Example:**
```capl
long ret;
dword count;
distObjDataRef * data;

data = lookupConsumedData("MyNamespace::MyObject.myData");
count = data.GetUpdateCount();

TestStep("Action", "Wait for next update");
ret = TestWaitForUpdateCountGreater(data, count, 500);

if (ret == 1)
  TestStepPass("Result", "Update counter incremented");
else
  TestStepFail("Result", "No further update (ret=%d)", ret);
```

---

### TestWaitForChangeCountGreater

**Signature:**
```capl
long TestWaitForChangeCountGreater(
    valueHandle * value,
    dword referenceCount,
    dword timeoutMs
);
```

**Description:**

Analogous to `TestWaitForUpdateCountGreater`, but based on the change counter.

**Return values:**
- Same as `TestWaitForUpdate`.

**Example:**
```capl
long ret;
dword count;
distObjDataRef * data;

data = lookupConsumedData("MyNamespace::MyObject.myData");
count = data.GetChangeCount();

ret = TestWaitForChangeCountGreater(data, count, 500);

if (ret == 1)
  TestStepPass("Result", "Change counter incremented");
else
  TestStepFail("Result", "No further change (ret=%d)", ret);
```

---

### TestWaitForNextCall

**Signature:**
```capl
long TestWaitForNextCall(<methodRef> * method, dword timeoutMs);
```

**Description:**

Waits for the next method call at a PROVIDER endpoint.

**Supported variants:**
- `providedMethodRef *`
- `distObjMethodRef *`

**After successful wait:**
- Access call information via `method.CurrentCCO`.

**Return values:**
- Same as `TestWaitForUpdate`.

**Example:**
```capl
long ret;
distObjMethodRef * method;

method = lookupProvidedMethod("MyNamespace::MyService.myMethod");

TestStep("Action", "Wait for method call");
ret = TestWaitForNextCall(method, 300);

if (ret == 1)
  TestStepPass("Result", "Method call received");
else
  TestStepFail("Result", "No method call (ret=%d)", ret);
```

---

### TestWaitForAnswer

**Signature:**
```capl
long TestWaitForAnswer(callContext cco, dword timeoutMs);
```

**Description:**

Waits for the reply to an ASYNCHRONOUS method call (`distObjMethodRef::CallAsync`).

**After successful wait:**
- Return value: `cco.Result`
- Out-parameters: accessible via `callContext`

**Return values:**
- Same as `TestWaitForUpdate`.

**Example:**
```capl
long ret;
callContext ctx;

TestStep("Action", "Start asynchronous method call");
ctx = MyNamespace::MyService.myMethod.CallAsync(42);

ret = TestWaitForAnswer(ctx, 1000);

if (ret == 1)
  TestStepPass("Result", "Answer received, Result=%d", ctx.Result);
else
  TestStepFail("Result", "No answer received (ret=%d)", ret);
```

---

### testWaitForValueChangePropagation

**Signature:**
```capl
long testWaitForValueChangePropagation(dword timeoutMs);
```

**Description:**

Waits for value changes (DOs, system variables, environment variables) to propagate into asynchronous test evaluation.

**Typical use:**
- Stabilization before checks
- Avoiding race conditions

**Return values:**
- Same as `TestWaitForUpdate`.

**Example:**
```capl
long ret;

TestStep("Action", "Wait for value change propagation");
ret = testWaitForValueChangePropagation(200);

if (ret == 1)
  TestStepPass("Result", "Propagation complete");
else
  TestStepFail("Result", "Propagation failed");
```

---

## General Test Functions

Use these in any test module to structure test steps, verdicts, and timing.

### TestStep

**Signature:**
```capl
void TestStep(char Identifier[], char Description[], ...);
```

**Description:**

Reports a neutral test step in the test report. This function has NO influence on the verdict of the test case.

**Typical use:**
- Description of setup steps
- Documentation of actions
- Structuring test execution

**Parameters:**
- `Identifier` — Short identifier or number of the test step
- `Description` — Description of the test step; printf-like formatting allowed

**Example:**
```capl
TestStep("Setup", "Initialize test system");
```

---

### TestStepPass

**Signature:**
```capl
void TestStepPass(char Identifier[], char Description[], ...);
```

**Description:**

Reports a successful test step.

**Effects:**
- Test step shown as PASS in report
- Test case verdict remains PASS (or better)

**Example:**
```capl
TestStepPass("Check", "Expected behavior observed");
```

---

### TestStepFail

**Signature:**
```capl
void TestStepFail(char Identifier[], char Description[], ...);
```

**Description:**

Reports a failed test step.

**Important:**
- Sets the verdict of the current test case to FAIL automatically.
- Further test steps can technically still run, but the test case remains FAIL.

**Example:**
```capl
TestStepFail("Check", "Deviation from expected behavior detected");
```

---

### TestStepWarning

**Signature:**
```capl
void TestStepWarning(char Identifier[], char Description[], ...);
```

**Description:**

Reports a test step with warning character.

**Meaning:**
- Behavior is not strictly wrong.
- May, however, lead to problems later.

**Verdict:**
- Test case remains PASS.

**Example:**
```capl
TestStepWarning("Timing", "Response time near limit");
```

---

### TestStepInconclusive

**Signature:**
```capl
void TestStepInconclusive(char Identifier[], char Description[], ...);
```

**Description:**

Reports a test step that is neither uniquely PASS nor FAIL.

**Effects:**
- Test case verdict is set to INCONCLUSIVE.

**Example:**
```capl
TestStepInconclusive("Check", "Test result not uniquely assessable");
```

---

### TestStepBegin

**Signature:**
```capl
void TestStepBegin(char Identifier[], char Description[]);
```

**Description:**

Begins a multi-part test step.

**Typical use:**
- Grouping multiple actions/checks into one logical test step.

**Note:**
- Conclusion occurs implicitly through subsequent TestStep* calls.

**Example:**
```capl
TestStepBegin("Init", "Initialize multiple components");
TestStep("Init.1", "Component A initialized");
TestStep("Init.2", "Component B initialized");
TestStepPass("Init", "Initialization complete");
```

---

### TestGroupBegin

**Signature:**
```capl
void TestGroupBegin(char Title[], char Description[]);
```

**Description:**

Opens a test group for logical structuring of the test report.

**Properties:**
- Test groups can be nested.
- Affects only the report structure.

**Example:**
```capl
TestGroupBegin("Power Management", "Tests for power management");
TestStep("PM.1", "Check power-up");
```

---

### TestGroupEnd

**Signature:**
```capl
void TestGroupEnd();
```

**Description:**

Closes the most recently opened test group.

**Note:**
- `TestGroupBegin` and `TestGroupEnd` must be paired.

**Example:**
```capl
TestGroupEnd();
```

---

### TestCaseFail

**Signature:**
```capl
void TestCaseFail();
```

**Description:**

Sets the verdict of the current test case explicitly to FAIL.

**Differences from TestStepFail:**
- No report entry
- Pure verdict control instrument

**Example:**
```capl
TestCaseFail();
```

---

### TestWaitForTimeout

**Signature:**
```capl
void TestWaitForTimeout(dword timeoutMs);
```

**Description:**

Waits for the specified time span.

**Properties:**
- Blocking wait function
- Writes an entry into the test report

**Example:**
```capl
TestStep("Wait", "Wait for stabilization");
TestWaitForTimeout(100);
TestStepPass("Wait", "Wait time elapsed");
```

---

### TestWaitForTimeoutSilent

**Signature:**
```capl
void TestWaitForTimeoutSilent(dword timeoutMs);
```

**Description:**

Equivalent to `TestWaitForTimeout`, but does NOT produce a report entry.

**Typical use:**
- Short technical wait times
- Avoiding report noise

**Example:**
```capl
TestWaitForTimeoutSilent(50);
```

---

## Common Mistakes

### Using TestWaitForUpdate when an update may already have occurred

WRONG:
```capl
// Trigger sent, then wait — the update may have arrived before the call
MyNamespace::MyService.myData.Set(42);
ret = TestWaitForUpdate(data, 200);  // may miss the update
```

RIGHT:
```capl
// Capture the update count before triggering, then wait for it to increase
dword count = data.GetUpdateCount();
MyNamespace::MyService.myData.Set(42);
ret = TestWaitForUpdateCountGreater(data, count, 200);
```

`TestWaitForUpdate` only considers updates that arrive *after* the call. If the update arrives in the gap between the trigger and the call, it is silently missed. Capture the counter first and use `TestWaitForUpdateCountGreater` instead.

---

### Confusing TestWaitForUpdate with TestWaitForChange

WRONG:
```capl
// Want to detect a value change, but use update — fires even when value is identical
ret = TestWaitForUpdate(data, 500);
if (ret == 1)
  TestStepPass("Check", "Value changed");
```

RIGHT:
```capl
// Use TestWaitForChange to require an actual value change
ret = TestWaitForChange(data, 500);
if (ret == 1)
  TestStepPass("Check", "Value changed");
```

An *update* means a new transmission occurred; a *change* means the value itself differs from its previous content. Using the wrong function leads to false positives (update) or missed events when `[EnableChangeInfo]` is absent (change).

---

### Using TestWaitForChange without enabling [EnableChangeInfo]

WRONG:
```capl
// [EnableChangeInfo] not set on the DO — TestWaitForChange will never fire
ret = TestWaitForChange(data, 500);
```

RIGHT:
```capl
// Ensure [EnableChangeInfo] is set in the vCDL definition, then call:
ret = TestWaitForChange(data, 500);
```

`TestWaitForChange` and `TestWaitForChangeFlag` require the `[EnableChangeInfo]` attribute on the Distributed Object. Without it, the change counter is never incremented and the function always times out.

---

### Treating TestStep as a verdict-setting function

WRONG:
```capl
// Developer thinks this marks the test as passed
TestStep("Check", "Value is correct");
```

RIGHT:
```capl
// Use the explicit verdict functions to set the outcome
TestStepPass("Check", "Value is correct");
```

`TestStep` produces a neutral report entry with no effect on the test case verdict. Only `TestStepPass`, `TestStepFail`, `TestStepInconclusive`, or `TestCaseFail` actually affect the verdict.

---

### Forgetting to pair TestGroupBegin with TestGroupEnd

WRONG:
```capl
TestGroupBegin("Power Management", "PM tests");
TestStep("PM.1", "Check power-up");
// TestGroupEnd() omitted — report structure is corrupted
```

RIGHT:
```capl
TestGroupBegin("Power Management", "PM tests");
TestStep("PM.1", "Check power-up");
TestGroupEnd();
```

Every `TestGroupBegin` must have a matching `TestGroupEnd`. Omitting it corrupts the hierarchical structure of the test report and may cause subsequent groups or test cases to appear nested incorrectly.

---

### Ignoring the return value of TestWait* functions

WRONG:
```capl
TestWaitForUpdate(evt, 300);
// Assume success, access evt unconditionally
long val = evt.Value;
```

RIGHT:
```capl
ret = TestWaitForUpdate(evt, 300);
if (ret != 1)
{
  TestStepFail("Check", "No update received (ret=%d)", ret);
  return;
}
long val = evt.Value;
```

All `TestWait*` functions return `1` on success, `0` on timeout, and negative values on error. Ignoring the return value means timeouts and errors go undetected, producing misleading PASS verdicts or undefined behavior when accessing stale data.

---

### Using TestWaitForTimeout instead of TestWaitForTimeoutSilent for short technical delays

WRONG:
```capl
// Adds a report entry for every 10 ms stabilization wait, cluttering the report
TestWaitForTimeout(10);
```

RIGHT:
```capl
// Silent variant — same blocking wait, no report entry
TestWaitForTimeoutSilent(10);
```

`TestWaitForTimeout` always writes an entry into the test report. For frequent or purely technical stabilization waits, use `TestWaitForTimeoutSilent` to keep the report readable.
