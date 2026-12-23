# Test Units

Writing Python test code. The `.vtestunit.yaml` / `.vtesttree.yaml` format — structure, parameterization, traceability, stimulation — is language-agnostic. Invoke the **`canoe-medtech-se-tests`** skill and read its `references/test-unit-yaml.md` before wiring anything up; this file covers only the Python side.

Python appears in two roles, with **different modules and different APIs**:

| | Sequential test | Concurrent test |
|---|---|---|
| Module | `vector.canoe.tfs` | `vector.canoe.tfs_concurrent` |
| Declaration | `@export` + `@test_case` on a function (handlers: optional `tfs.test_script` class) | `tfs_concurrent.test_script` on a class |
| Lifecycle | the function body | `test_unit_start`, `test_unit_pre_stop` methods |
| Reporting | `Report.test_step_pass("...")` | `Report.test_pass(handle, statement, detail)` |
| Waiting | `vector.canoe.threading` blocks the test case | never block — react to events |

Worked examples: [test_unit_signals.py](../examples/test_unit_signals.py) (signal-based) and [test_unit_do.py](../examples/test_unit_do.py) (Distributed Objects).

## Sequential test cases

Mark each `python-test-case` of the test tree with `@vector.canoe.tfs.export` and `@vector.canoe.tfs.test_case`. **`export` is what makes the function referenceable from the test tree.**

```python
import vector.canoe
import vector.canoe.tfs

@vector.canoe.tfs.export
@vector.canoe.tfs.test_case
def test_fan_starts():
    ...
```

Never use `assert` inside a test case — a raised `AssertionError` aborts the case instead of producing a verdict. Report with `Report.test_step_pass()` / `test_step_fail()` instead, or use the validation helpers, which check a value entity and report the step themselves. The **step name comes first**: `vector.canoe.tfs.test_validate_impl_value("step", entity, expected)`, `test_validate_phys_value(...)`, `test_validate_raw_value(...)`, `test_validate_value(...)`, and the `_in_range` / `_outside_range` forms `(step, entity, low_limit, high_limit)`. They return a `ValidationErrorCode` (`CORRECT_FUNCTIONALITY` = pass).

Event handlers in a sequential test unit (e.g. an `@on_call` provider the test needs, `@on_change`, `@on_key`) go into a class decorated with `@vector.canoe.tfs.test_script`. CANoe instantiates it and registers its handlers while the test unit runs:

```python
@vector.canoe.tfs.test_script
class Providers:
    @vector.canoe.on_call(MyNs.providerDo.myMethod)
    def handle_my_method(self, in_param: int):
        return in_param * 2
```

`@vector.canoe.tfs.test_sequence` marks a sequence, `@vector.canoe.tfs.test_function` a reusable helper (also used for a fixture's `python-preparation` / `python-completion`). Both take `export` the same way.

Parameters come from `params:` (or `param-values` / `param-vectors`) in the test tree:

```python
@vector.canoe.tfs.export
@vector.canoe.tfs.test_case
def test_with_params(count: int, expected: int):
    ...
```

## Reporting and verdicts

`vector.canoe.tfs.Report` has one function per verdict: `test_step()` (no verdict impact), `test_step_pass()`, `test_step_warning()` (verdict unchanged, warning shown), `test_step_inconclusive()`, `test_step_fail()`, `test_step_error_in_test_system()`.

Verdicts propagate to the test case and test unit; a higher-priority verdict is never overwritten by a lower one (`none < pass < inconclusive < fail < error in test system`).

The default verdict of a test case is `none`, so a successful check must be reported with an explicit `test_step_pass()` — a case that simply does not fail is *not* a pass, unlike in pytest. Python **breaks on fail by default**, but not at the failing step: code and further `Report` calls after `test_step_fail()` still run, and the case is aborted at the **next wait** (`vector.canoe.threading`). If nothing may run after a fail, `return` explicitly. `@vector.canoe.tfs.test_case(break_on_fail=False)` keeps running after a fail.
The full language-agnostic rules are under *Verdicts* in the `canoe-medtech-se-tests` skill's `references/test-unit-yaml.md`.

`Report` also enriches the report: `add_comment`, `add_image`, `add_window_capture`, `test_case_title`, `test_case_description`, `test_case_measured_value`, `add_sut_info`, `add_external_reference`.

`Report` functions run only on the CANoe measurement thread; called directly from a coroutine they raise `RuntimeError`. From an async function, call them through `await vector.canoe.asio.defer(Report.test_step, ...)`.

### Traceability

```python
@vector.canoe.tfs.export
@vector.canoe.tfs.trace_item("CLS-511")
@vector.canoe.tfs.test_case_id("3")
@vector.canoe.tfs.test_case
def my_test_case():
    ...
```

Both must sit **above** `@test_case`; several `trace_item` decorators may be applied. The test tree's `trace-items:` / `id:` keys do the same declaratively — prefer those unless the link must live in the source. Note that the test tree's `id:` overwrites that set via decorator. The `trace-items:` from the test tree and from the Python decorator, however, are both considered.

## Waiting and checking

All wait functions in `vector.canoe.threading` block the Python flow without blocking the measurement thread. They return a `WaitingErrorCode` — **always check it** to distinguish `EVENT_OCCURRED` from `TIMEOUT` or an error.

> **Scope:** these are backed by Test Feature Set wait functions and only work in test-unit code. From an application model they return `GENERAL_ERROR` immediately. Use `vector.canoe.asio` there instead, or a `Timer` / `MsTimer` — both provided by the `vector.canoe` package, not by Python's own `threading`/`time`.

They take the **symbol itself, not its value**, and the value entity is reached through `application_layer.` like every other symbol in this skill (see `distributed_objects_access.md`):

```python
import vector.canoe.threading
import application_layer
from vector.canoe.threading import wait_for_timeout, WaitingErrorCode

wait_for_timeout(500)                       # non-blocking equivalent of time.sleep

if vector.canoe.threading.wait_for_impl_value(
        application_layer.Door.Lock.lockState, 1, 1000) \
        == WaitingErrorCode.EVENT_OCCURRED:          # (entity, value, timeout_ms)
    ...
```

Signatures: `wait_for_impl_value(value_entity, awaited_value, timeout)`, range forms `(value_entity, low_limit, high_limit, timeout)`, `wait_for_timeout(timeout_in_ms)`; the keyword names work as keywords too.

- `wait_for_impl_value` / `wait_for_phys_value` / `wait_for_raw_value` / `wait_for_value` — a specific value
- `wait_for_impl_value_in_range` / `wait_for_phys_value_in_range`, `wait_for_impl_value_outside_range` / `wait_for_phys_value_outside_range` — return immediately if the condition already holds
- `wait_for_update` / `wait_for_change`, `wait_for_update_count_greater` / `wait_for_change_count_greater`, `wait_for_update_flag` / `wait_for_change_flag` — an update or a change. `wait_for_update`/`wait_for_change` only see events that occur **while waiting**; `..._count_greater(entity, n, timeout)` also counts earlier ones since measurement start / `reset_value_state()`; `..._flag` since the last `clear_update_flag()`. Valid for DO members, system variables and symbolic signals.
- `vector.canoe.asio.value_update()` / `value_change()` are the coroutine alternative, awaited rather than blocking, and they return the new value.
- `wait_for_next_call(method, timeout)` — returns a named tuple `(wait_result, call_context)`; `call_context` is `None` on timeout. `wait_for_answer(cco, timeout=...)` — waits for the answer to a `call_async()` that returned a CCO (no callback); returns a `WaitingErrorCode`.
- `UserEvent` — a no-argument constructor, `set()` (may be called from a background thread or coroutine), and `wait(time_out_ms)`

There is no "stays in range for T" wait. Express it as an `..._outside_range` wait whose `TIMEOUT` is the pass verdict — the value never left the band. Beware the blind spot: a value that is never written also times out, so a silent symbol passes. Add an update check when silence would itself be a defect.

**Signals:** the wait functions take a **symbolic signal object** from the generated `signals` package (`import signals`, see `signal_access.md`), e.g. `wait_for_phys_value(signals.FanStatus.FanSpeed, 3000, 2000)` — not a name string. Name-based access via `vector.canoe.signals` has no value entity, so with it only two patterns exist: a steady-state check after one `wait_for_timeout(...)` (what [test_unit_signals.py](../examples/test_unit_signals.py) does), or polling in short slices. For "reaches X within T" use the symbolic signal with a value wait instead. Signal event handlers in a `tfs.test_script` class use `@vector.canoe.on_change(signals.X)` as well.

Combine conditions with the `join_*` counterparts (`join_change`, `join_update`, `join_impl_value`, `join_phys_value_in_range`, `join_for_next_call`, `join_for_answer`, ...). Each returns a handle; pass the **list** of handles to the wait:

```python
j1 = vector.canoe.threading.join_update(application_layer.Ns.do.a)
j2 = vector.canoe.threading.join_impl_value(application_layer.Ns.do.b, 5)
r = vector.canoe.threading.wait_for_any_joined_event([j1, j2], 1000)  # 1-based index of the event, or a WaitingErrorCode
```

`wait_for_all_joined_events(joined_events, timeout)` works the same way.

## Concurrent test logic

There are no test-case functions. Each `handle:` from the unit file's `test-cases:` list becomes an attribute of the generated `test_case_handles` module, and any handler may report against it. Decorate **one class** with `@test_script` and **never block**.

```python
import vector.canoe
import vector.canoe.tfs_concurrent
import application_layer
import test_case_handles


@vector.canoe.tfs_concurrent.test_script
class TestUnit:
    @vector.canoe.on_change(application_layer.MyNamespace.MyObject.Trigger)
    def on_trigger_change(self):
        application_layer.MyNamespace.MyObject.Counter = (
            application_layer.MyNamespace.MyObject.Counter.copy() + 1
        )

    def test_unit_start(self):
        ...

    def test_unit_pre_stop(self):
        counter = application_layer.MyNamespace.MyObject.Counter.copy()
        if counter > 0:
            vector.canoe.tfs_concurrent.Report.test_pass(
                test_case_handles.HandlerFired, "HandlerFired",
                f"The on_change handler fired (Counter={counter}).")
        else:
            vector.canoe.tfs_concurrent.Report.test_fail(
                test_case_handles.HandlerFired, "HandlerFired",
                "The on_change handler did not fire (Counter=0).")
```

- Handlers: `@vector.canoe.on_change(...)`, `@vector.canoe.on_update(...)` and the other CANoe event decorators.
- DO members: read a snapshot with `.copy()`, write with plain assignment.
- `test_unit_start` runs before stimulation, `test_unit_pre_stop` after it and after any `test-unit-end` delay — the last point at which reporting still works.
- Report with `tfs_concurrent.Report.test_pass` / `test_fail` / `test_inconclusive` / `test_warning` / `test_comment` / `test_error_in_test_system`, all taking `(handle, statement, detail="")`. `tfs_concurrent` also offers the `test_validate_*` helpers.
- `vector.canoe.tfs_concurrent.trigger_test_unit_end()` ends the unit from code (`test_unit_pre_stop` runs right away).
- Never import `vector.canoe.threading` in concurrent logic: the unit is rejected and the measurement does not start.

What belongs in each handler, how to phrase a statement, and when a verdict must be inconclusive are the same in every language — see *Writing the test logic* in the `canoe-medtech-se-tests` skill's `references/test-unit-yaml.md`.

## Common Mistakes

Failures with no compile error and no obvious symptom:

**1. Using `assert` instead of the `Report` API**
The `AssertionError` aborts the test case instead of recording a verdict.

**2. Mixing the two modules**
`tfs.Report.test_step_pass` in concurrent logic, or `tfs_concurrent` in a sequential test case. They are different worlds — see the table at the top. A sequential unit whose Python file references `vector.canoe.tfs_concurrent` anywhere (even a lazy import inside a function) is rejected and the measurement does not start.

**3. Missing `@export`, or the case not named in the test tree**
Either way the case is silently never executed.

**4. Placing `trace_item` / `test_case_id` below `test_case`**
They must sit above `@test_case` or they silently have no effect.

## Exact signatures

This file covers the patterns needed for typical test units, not the full API. For exact signatures, parameter names and the full `Report` member list, query the `vector-ai-knowledge` MCP server before writing code.
