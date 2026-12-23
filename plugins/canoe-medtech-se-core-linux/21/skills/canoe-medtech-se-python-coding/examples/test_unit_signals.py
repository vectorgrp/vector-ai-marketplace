"""Example CANoe Python test unit for signal-based fan simulation.

Every check here is a steady-state assertion after a settle dwell: stimulate,
wait_for_timeout, then read. That is the correct shape for "the fan has settled
at this speed". It is NOT the shape for "the fan reaches 3000 within 2 s" --
for that, use the symbolic signal object (import signals) with a value wait,
e.g. wait_for_phys_value(signals.FanStatus.FanSpeed, 3000, 2000), because
name-based signal access has no value entity to wait on.
See references/test-units.md, "Waiting and checking".
"""

import vector.canoe
import vector.canoe.signals
import vector.canoe.tfs
from vector.canoe.threading import wait_for_timeout


TEMPERATURE_SIGNAL = "TemperatureData::AverageTemperature"
FAN_MODE_SIGNAL = "FanControl::FanMode"
TARGET_TEMPERATURE_SIGNAL = "FanControl::TargetTemperature"
FAN_SPEED_SIGNAL = "FanStatus::FanSpeed"
FAN_ACTIVE_SIGNAL = "FanStatus::FanActive"

FAN_MODE_OFF = 0
FAN_MODE_ON = 1
FAN_MODE_AUTO = 2


def _is_within_margin(actual, expected, margin=75):
    return abs(float(actual) - float(expected)) <= float(margin)


def _expected_auto_rpm(target_temp, current_temp):
    if current_temp < target_temp:
        return 0
    temp_steps = max(1, int(current_temp - target_temp))
    return min(6000, temp_steps * 150)


def assert_fan_state(step_name, expected_rpm, expected_active):
    actual_rpm = vector.canoe.signals.get_signal_value(FAN_SPEED_SIGNAL)
    actual_active = vector.canoe.signals.get_signal_value(FAN_ACTIVE_SIGNAL)

    if _is_within_margin(actual_rpm, expected_rpm) and actual_active == expected_active:
        vector.canoe.tfs.Report.test_step_pass(
            step_name,
            f"Fan state matches: expected rpm={expected_rpm}, active={expected_active}; "
            f"actual rpm={actual_rpm:.1f}, active={actual_active}.",
        )
    else:
        vector.canoe.tfs.Report.test_step_fail(
            step_name,
            f"Fan state mismatch: expected rpm={expected_rpm}, active={expected_active}; "
            f"actual rpm={actual_rpm:.1f}, active={actual_active}.",
        )


@vector.canoe.tfs.export
@vector.canoe.tfs.test_case
def test_auto_mode_tracks_temperature():
    case_id = "AutoMode"

    vector.canoe.signals.set_signal_value(FAN_MODE_SIGNAL, float(FAN_MODE_AUTO))
    vector.canoe.signals.set_signal_value(TARGET_TEMPERATURE_SIGNAL, 20.0)

    vector.canoe.signals.set_signal_value(TEMPERATURE_SIGNAL, 19.0)
    wait_for_timeout(1000)
    assert_fan_state(f"{case_id}.19deg", 0.0, 0)

    vector.canoe.signals.set_signal_value(TEMPERATURE_SIGNAL, 30.0)
    expected_30 = _expected_auto_rpm(20.0, 30.0)
    wait_for_timeout(1000)
    assert_fan_state(f"{case_id}.30deg", expected_30, 1)

    vector.canoe.signals.set_signal_value(TEMPERATURE_SIGNAL, 25.0)
    expected_25 = _expected_auto_rpm(20.0, 25.0)
    wait_for_timeout(1000)
    assert_fan_state(f"{case_id}.25deg", expected_25, 1)


@vector.canoe.tfs.export
@vector.canoe.tfs.test_case
def test_fan_on_then_off():
    case_id = "FanOnOff"

    vector.canoe.signals.set_signal_value(FAN_MODE_SIGNAL, float(FAN_MODE_ON))
    vector.canoe.signals.set_signal_value(TARGET_TEMPERATURE_SIGNAL, 20.0)
    vector.canoe.signals.set_signal_value(TEMPERATURE_SIGNAL, 30.0)

    wait_for_timeout(1000)
    assert_fan_state(f"{case_id}.On", 3000, 1)

    vector.canoe.signals.set_signal_value(FAN_MODE_SIGNAL, float(FAN_MODE_OFF))
    wait_for_timeout(1000)
    assert_fan_state(f"{case_id}.Off", 0.0, 0)
