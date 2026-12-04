"""Example CANoe Python test unit for DO-based fan simulation."""

import vector.canoe
import vector.canoe.tfs
from application_layer.ClimateSimulation import FanController, TemperatureSensor, HMI
from vector.canoe.threading import wait_for_timeout, wait_for_next_call


FAN_MODE_OFF = 0
FAN_MODE_ON = 1
FAN_MODE_AUTO = 2
TIMEOUT_MS = 1000
RPM_MARGIN = 75


def _expected_auto_rpm(target_temp_phys, current_temp_phys):
    # Temperature is a double, so calculate_fan_speed receives physical values (°C).
    if current_temp_phys < target_temp_phys:
        return 0
    temp_steps = max(1, int(current_temp_phys - target_temp_phys))
    return min(6000, temp_steps * 150)


def assert_fan_state(step_name, expected_rpm, expected_active):
    actual_rpm = FanController.fanControlProvidedDO.fanSpeed.copy()
    actual_active = FanController.fanControlProvidedDO.fanActive.copy()

    if (
        abs(float(actual_rpm) - float(expected_rpm)) <= RPM_MARGIN
        and actual_active == expected_active
    ):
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
    HMI.fanControlDO.try_set_fan_mode.call_async(FAN_MODE_AUTO)

    FanController.fanControlProvidedDO.targetTemperature.phys_value = 20.0

    TemperatureSensor.temperatureSensorProvidedDO.measurement.phys_value = 19.0
    wait_for_timeout(TIMEOUT_MS)
    assert_fan_state(f"{case_id}.19deg", 0.0, False)

    TemperatureSensor.temperatureSensorProvidedDO.measurement.phys_value = 30.0
    expected_30 = _expected_auto_rpm(20.0, 30.0)
    wait_for_timeout(TIMEOUT_MS)
    assert_fan_state(f"{case_id}.30deg", expected_30, True)

    TemperatureSensor.temperatureSensorProvidedDO.measurement.phys_value = 25.0
    expected_25 = _expected_auto_rpm(20.0, 25.0)
    wait_for_timeout(TIMEOUT_MS)
    assert_fan_state(f"{case_id}.25deg", expected_25, True)


@vector.canoe.tfs.export
@vector.canoe.tfs.test_case
def test_fan_on_then_off():
    case_id = "FanOnOff"

    HMI.fanControlDO.try_set_fan_mode.call_async(FAN_MODE_ON)
    FanController.fanControlProvidedDO.targetTemperature.phys_value = 20.0
    TemperatureSensor.temperatureSensorProvidedDO.measurement.phys_value = 30.0

    wait_for_timeout(TIMEOUT_MS)
    assert_fan_state(f"{case_id}.On", 3000, True)

    HMI.fanControlDO.try_set_fan_mode.call_async(FAN_MODE_OFF)
    wait_for_timeout(TIMEOUT_MS)
    assert_fan_state(f"{case_id}.Off", 0, False)
