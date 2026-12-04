# --------------------------------------------------------------------------
# Copyright (c) by Vector Informatik GmbH
# --------------------------------------------------------------------------
# DO-based fan controller simulation example using the vCDL in example.vcdl.

import random
import vector.canoe
from application_layer import ClimateSimulation
from application_layer.ClimateSimulation import FanController, TemperatureSensor


@vector.canoe.measurement_script
class FanControllerApplication:
    def initialize(self):
        self.max_fan_speed_rpm = 6000
        self.min_fan_speed_rpm = 150
        self.on_mode_fan_speed_rpm = 3000

        # Explicit registration, use decorator alternatively
        FanController.fanControlProvidedDO.try_set_fan_mode.set_call_handler(
            self._try_set_fan_mode
        )

    def start(self):
        FanController.fanControlProvidedDO.fanMode.symb_value = (
            ClimateSimulation.FanMode.AUTO
        )  # enums are set through symb_value
        FanController.fanControlProvidedDO.targetTemperature.phys_value = 25
        TemperatureSensor.temperatureSensorProvidedDO.measurement.phys_value = 25
        FanController.fanControlProvidedDO.fanSpeed = 0
        FanController.fanControlProvidedDO.fanActive = False

        self._calculate_and_publish_status()
        vector.canoe.write("FanController application started")

    def stop(self):
        vector.canoe.write("FanController application stopped")

    @vector.canoe.on_change(FanController.fanControlProvidedDO.targetTemperature)
    def on_target_temperature_changed(self):
        self._calculate_and_publish_status()

    @vector.canoe.on_change(FanController.fanControlProvidedDO.fanMode)
    def on_fan_mode_changed(self):
        self._calculate_and_publish_status()

    @vector.canoe.on_change(TemperatureSensor.temperatureSensorProvidedDO.measurement)
    def on_temperature_measurement_changed(self):
        self._calculate_and_publish_status()

    @vector.canoe.on_call(FanController.fanControlProvidedDO.calculate_fan_speed)
    def on_calculate_fan_speed_called(
        self, average_temperature: float, mode: int, target_temperature: float
    ):
        # Temperatures are physical values in °C (Temperature is a double).

        if mode == 0:  # OFF
            fan_speed = 0
        elif mode == 1:  # ON
            fan_speed = self.on_mode_fan_speed_rpm
        else:  # AUTO
            if average_temperature < target_temperature:
                fan_speed = 0
            else:
                temp_steps = max(1, int(average_temperature - target_temperature))
                fan_speed = min(
                    self.max_fan_speed_rpm, temp_steps * self.min_fan_speed_rpm
                )

        result = ClimateSimulation.FanCalculationResult()
        result.fanSpeed = fan_speed
        result.fanActive = fan_speed > 0
        return result

    # Provided method implementation for try_set_fan_mode(inout FanMode requestedMode is read and set via .value property)
    def _try_set_fan_mode(self, requested_mode) -> bool:

        # 10% rejection behavior: force OFF and return false.
        if random.random() < 0.10:
            requested_mode.value = 0  # OFF
            FanController.fanControlProvidedDO.fanMode.symb_value = (
                ClimateSimulation.FanMode.OFF
            )
            self._calculate_and_publish_status()
            vector.canoe.write(
                "try_set_fan_mode rejected: cannot change mode, forcing OFF"
            )
            return False

        FanController.fanControlProvidedDO.fanMode.symb_value = (
            ClimateSimulation.FanMode(requested_mode.value)
        )
        self._calculate_and_publish_status()
        return True

    def _calculate_and_publish_status(self):
        mode = int(FanController.fanControlProvidedDO.fanMode.symb_value)

        # Methods are always called with impl values (the type specified in the vCDL).
        # Temperature is a double, so impl_value is the physical value (in °C).
        result = FanController.fanControlProvidedDO.calculate_fan_speed.call(
            TemperatureSensor.temperatureSensorProvidedDO.measurement.impl_value,
            mode,
            FanController.fanControlProvidedDO.targetTemperature.impl_value,
        )

        FanController.fanControlProvidedDO.fanSpeed = int(result.fanSpeed)
        FanController.fanControlProvidedDO.fanActive = bool(result.fanActive)

        vector.canoe.write(
            f"status: temp={TemperatureSensor.temperatureSensorProvidedDO.measurement.phys_value:.1f}C, mode={mode}, "
            f"target={FanController.fanControlProvidedDO.targetTemperature.phys_value:.1f}C, speed={int(result.fanSpeed)}rpm, active={bool(result.fanActive)}"
        )
