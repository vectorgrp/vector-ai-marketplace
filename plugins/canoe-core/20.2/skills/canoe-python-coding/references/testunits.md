## Test Units

Tests can be implemented in python. See the `canoe-tests` skill for an overview over tests in CANoe and how to manage test units through the CANoe MCP Server. The Test Cases can then be run in CANoe during an active measurement. Please check out the `examples/test_unit.py` for an example test unit.

Mark the testcases with `@vector.canoe.tfs.export` and `@vector.canoe.tfs.test_case`. Never use Assertions within these testcases. Use `vector.canoe.tfs.Report.test_step_pass()` and `vector.canoe.tfs.Report.test_step_fail()` to report test results. These functions can only be executed in the CANoe measurement thread, so within an async function, call them within `vector.canoe.defer()`.

### Test step verdicts and report content

`vector.canoe.tfs.Report` provides one function per test step verdict: `test_step()` (reported without influencing the verdict), `test_step_pass()`, `test_step_warning()` (verdict unchanged, warning shown in the report), `test_step_inconclusive()`, `test_step_fail()`, and `test_step_error_in_test_system()`. Test step verdicts propagate to the test case and test unit verdict; a higher-priority verdict is never overwritten by a lower one (priority: none < pass < inconclusive < fail < error in test system).

The `Report` class also provides functions to enrich the report, e.g. `add_comment`, `add_image`, `add_window_capture`, `test_case_title`, and `test_case_description`. Search the documentation for exact signatures.

### Traceability decorators

Link a test case to trace items or a test case ID with `@vector.canoe.tfs.trace_item("<UniqueID>")` and `@vector.canoe.tfs.test_case_id("<id>")`. Both must be placed above the `@vector.canoe.tfs.test_case` decorator; multiple `trace_item` decorators may be applied to one test case:

```python
@vector.canoe.tfs.export
@vector.canoe.tfs.trace_item("CLS-511")
@vector.canoe.tfs.test_case_id("3")
@vector.canoe.tfs.test_case
def my_test_case():
    ...
```

Oftentimes, you need to wait for certain events or a certain time in tests. Use the `vector.canoe.threading.UserEvent` class for waiting for events in a non-blocking way, while `vector.canoe.asio.run()` runs the asynchronous function for the actual test case.

### Including Python Tests in Test Units

Reference Python packages and modules in the vtestunit.yaml file using `source-file-path`. To add Python packages (files without test cases), use `python-package-path` with the path relative to the vtestunit.yaml file:

testunit.vtestunit.yaml (extract):
```yaml
sequential-tests:
  - source-file-path: testunit.vtesttree.yaml
  - source-file-path: some_test.py
  - python-package-path: ./ExampleHelper/shapeMath
```

You need to reference every testcase by their function name in the vtesttree.yaml file.

testunit.vtestunit.yaml (extract):
```yaml
test-tree:
  - python-test-case: test_one
  - python-test-case: test_two
```

Search the documentation for the vtestunit.yaml and vtesttree.yaml reference.

### Waiting for time or value changes

All wait functions from `vector.canoe.threading` block the Python execution flow without blocking the CANoe measurement thread. They return a `WaitingErrorCode` — always check it to distinguish `EVENT_OCCURRED` (success) from `TIMEOUT` or errors. These functions work only inside test modules/test units — called from an application model they return `GENERAL_ERROR` immediately without waiting.

**Wait for a fixed time:**
```python
from vector.canoe.threading import wait_for_timeout, WaitingErrorCode

result = wait_for_timeout(500)  # wait 500 ms
```

**Wait for a value to change** (ignores updates that keep the same value):
```python
from vector.canoe.threading import wait_for_change

result = wait_for_change(my_signal.value, timeout=2000)
if result == WaitingErrorCode.EVENT_OCCURRED:
    # value changed
```

**Wait for a specific impl or phys value:**
```python
from vector.canoe.threading import wait_for_impl_value, wait_for_phys_value

wait_for_impl_value(my_do.speed, awaited_value=100, timeout=3000)
wait_for_phys_value(my_do.temperature, awaited_value=85.0, timeout=3000)
```

**Wait for a value to enter or leave a range:**
```python
from vector.canoe.threading import wait_for_phys_value_in_range, wait_for_phys_value_outside_range

wait_for_phys_value_in_range(my_do.temperature, low_limit=60.0, high_limit=90.0, timeout=3000)
wait_for_phys_value_outside_range(my_do.temperature, low_limit=60.0, high_limit=90.0, timeout=3000)
```
The same functions exist for impl values: `wait_for_impl_value_in_range` and `wait_for_impl_value_outside_range`. If the condition is already met when the function is called, it returns immediately.

**Wait for any update** (triggers even if the value stays the same):
```python
from vector.canoe.threading import wait_for_update

wait_for_update(my_signal.value, timeout=1000)
```

Use `wait_for_change` when you care about the value actually changing. Use `wait_for_update` when you only need confirmation that the signal was re-sent.

**Wait for distributed-object method calls:** `vector.canoe.threading` also provides `wait_for_next_call` (blocks until a DO method is called next) and `wait_for_answer` (waits for the response of an asynchronous method call). Search the documentation for exact signatures before using them.

**Combine multiple wait conditions:** register join conditions with the `join_*` counterparts of the wait functions (`join_change`, `join_update`, `join_impl_value`, `join_phys_value_in_range`, `join_for_next_call`, ...), then block with `wait_for_any_joined_event(timeout)` or `wait_for_all_joined_events(timeout)`.
