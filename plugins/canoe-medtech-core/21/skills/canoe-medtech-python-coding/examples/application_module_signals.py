# --------------------------------------------------------------------------
# Copyright (c) by Vector Informatik GmbH
# --------------------------------------------------------------------------
# Signal-based fan simulation example using signals defined in example.dbc.

import vector.canoe
import vector.canoe.signals


TEMPERATURE_SIGNAL = "TemperatureData::AverageTemperature"
FAN_MODE_SIGNAL = "FanControl::FanMode"
TARGET_TEMPERATURE_SIGNAL = "FanControl::TargetTemperature"
FAN_SPEED_SIGNAL = "FanStatus::FanSpeed"
FAN_ACTIVE_SIGNAL = "FanStatus::FanActive"

FAN_MODE_OFF = 0
FAN_MODE_ON = 1
FAN_MODE_AUTO = 2


@vector.canoe.measurement_script
class FanSimulationSignals:
    def initialize(self):
        self.max_fan_speed_rpm = 6000
        self.min_fan_speed_rpm = 150
        self.on_mode_fan_speed_rpm = 3000
        self.default_target_temperature_deg_c = 25
        self.default_fan_mode = FAN_MODE_AUTO
        self.status_publish_interval_seconds = 0.1
        self.status_publish_timer = None

        self.current_fan_speed_rpm = 0
        self.current_fan_active = 0
        self.current_fan_mode = self.default_fan_mode
        self.current_target_temperature_deg_c = self.default_target_temperature_deg_c

    def start(self):
        self.current_fan_mode = self.default_fan_mode
        self.current_target_temperature_deg_c = self.default_target_temperature_deg_c
        self._calculate_and_publish(self._read_temperature())
        self._start_status_publish_timer()

    def stop(self):
        self._stop_status_publish_timer()

    @vector.canoe.signals.on_signal_change(TEMPERATURE_SIGNAL)
    def on_temperature_changed(self, physical_value):
        vector.canoe.write(f"Temperature changed: {physical_value:.1f} degC")
        # Raw value before DBC scaling/offset.
        raw_value = vector.canoe.signals.get_signal_raw_value_uint(TEMPERATURE_SIGNAL)
        if raw_value is not None:
            vector.canoe.write(f"Temperature raw={raw_value}")
        self._calculate_and_publish(physical_value)

    @vector.canoe.signals.on_signal_change(FAN_MODE_SIGNAL)
    def on_fan_mode_changed(self, physical_value):
        mode = int(physical_value)
        if mode not in (FAN_MODE_OFF, FAN_MODE_ON, FAN_MODE_AUTO):
            mode = FAN_MODE_AUTO

        self.current_fan_mode = mode
        vector.canoe.write(
            f"Control update: FanMode={self._fan_mode_label(mode)} ({mode})"
        )
        self._calculate_and_publish(self._read_temperature())

    @vector.canoe.signals.on_signal_change(TARGET_TEMPERATURE_SIGNAL)
    def on_target_temperature_changed(self, physical_value):
        self.current_target_temperature_deg_c = float(physical_value)
        vector.canoe.write(
            f"Control update: TargetTemperature={physical_value:.1f} degC"
        )
        self._calculate_and_publish(self._read_temperature())

    def _calculate_and_publish(self, temperature_deg_c):
        vector.canoe.write(
            f"Fan calc: mode={self._fan_mode_label(self.current_fan_mode)}, "
            f"temperature={temperature_deg_c:.1f} degC, target={self.current_target_temperature_deg_c:.1f} degC"
        )

        if self.current_fan_mode == FAN_MODE_OFF:
            fan_speed = 0
        elif self.current_fan_mode == FAN_MODE_ON:
            fan_speed = self.on_mode_fan_speed_rpm
        else:
            if temperature_deg_c < self.current_target_temperature_deg_c:
                fan_speed = 0
            else:
                temp_steps = max(
                    1, int(temperature_deg_c - self.current_target_temperature_deg_c)
                )
                fan_speed = min(
                    self.max_fan_speed_rpm, temp_steps * self.min_fan_speed_rpm
                )

        self.current_fan_speed_rpm = fan_speed
        self.current_fan_active = 1 if fan_speed > 0 else 0
        self._publish_fan_status()

        vector.canoe.write(
            f"Fan status: speed={fan_speed} rpm, active={self.current_fan_active}"
        )

    def _fan_mode_label(self, mode):
        if mode == FAN_MODE_OFF:
            return "Off"
        if mode == FAN_MODE_ON:
            return "On"
        return "Auto"

    def _publish_fan_status(self):
        vector.canoe.signals.set_signal_value(
            FAN_SPEED_SIGNAL, self.current_fan_speed_rpm
        )
        vector.canoe.signals.set_signal_value(
            FAN_ACTIVE_SIGNAL, self.current_fan_active
        )

    def _read_temperature(self):
        value = vector.canoe.signals.get_signal_value(TEMPERATURE_SIGNAL)
        return float(value) if value is not None else 0.0

    def _start_status_publish_timer(self):
        if not self.status_publish_timer:
            self.status_publish_timer = vector.canoe.Timer(
                self.status_publish_interval_seconds,
                self._publish_fan_status_periodically,
            )

        self.status_publish_timer.start()

    def _stop_status_publish_timer(self):
        if self.status_publish_timer:
            self.status_publish_timer.cancel()
            self.status_publish_timer = None

    def _publish_fan_status_periodically(self):
        self._publish_fan_status()
        if self.status_publish_timer:
            self.status_publish_timer.start()
