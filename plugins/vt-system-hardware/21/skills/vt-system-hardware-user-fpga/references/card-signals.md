# Card types and User FPGA ports

The port lists below come from the card templates in `<VT System Tools>\VTSFPGAAssets\HdlTemplates\UserVT*.vhd`. The project's own user VHDL file is authoritative, so always check it.

Every card also has these ports:
- `clk`, `areset`, `h_areset`
- `in_invar_update`
- `in_timestamp(63:0)`
- `debug_LED_1..5`
- `in_ibc_1..4` / `out_ibc_1..4`, inside the IBC region

Analog values are signed 32-bit integers in **µV**, or **µA** for currents.

| Card | `list_card_types` channels | Module I/O ports | Notes |
|---|---|---|---|
| **VT1004 / VT1004A / VT1104** (load & measurement) | 1–4 | `in_adc_1..4` (31:0, µV), `in_signal_1..4` (digital), `in_adc_update(4 DOWNTO 1)` | New ADC value every 4 µs, with a typical delay of 20 µs. Digital inputs have about 1 µs delay. The module is measurement only, so it has no analog outputs. |
| **VT2004 / VT2004A** (stimulation) | 1–4 | `out_dac_1..4` (31:0, µV) | 14-bit DAC; the value is sent when it changes. In CANoe set the channel to `StimulationMode Voltage` and `CurveType UserFPGA`. |
| **VT2516 / VT2516A** (digital) | 1–16 | `in_signal_1..16`, `in_adc_1..16` (12-bit resolution, multiplexed, 20–40 µs), `out_dac_1..16` (8-bit resolution), `in_adc_update(16 DOWNTO 1)` | For outputs, set CurveType UserFPGA. |
| **VT2710** (serial) | 1–4 Piggy 1–4, 5–6 SPI 1/2, 7–8 UART 1/2, 9–10 RS-485 1/2, 11–12 I2C 1/2, 13–14 LVDS 1/2, 15–16 DIO 1/2 | Per connector n = 1, 2: `in_conN_dio1`, `in_conN_dio2_rs232_rx`, `in_conN_dio3`, `in_conN_dio4_rs485_rx`, `in_conN_dio5`, `in_conN_dio6`, `in_conN_dio7_i2c_sda`, `in_conN_dio8_i2c_scl`; `out_conN_dio1_rs232_tx`, `out_conN_dio2`, `out_conN_dio3_rs485_tx`, `out_conN_dio4`, `out_conN_dio5_rs485_oe`, `out_conN_dio6`, `out_conN_dio7_i2c_sda`, `out_conN_dio8_i2c_scl`; `in_lvds_1..2`, `out_lvds_1..2` | Delays: DIO 80 ns in and 20 ns out (400 ns out on DIO 7–8), RS-485 50 ns, I2C 100 ns. In the CANoe `.vtcfg`, set the connector pins to `used-for: fpga`. The manual's `io_in_con…` names are outdated, so use the template names. Examples: `VT2710SPIUserFPGA`, `VT2710I2CUserFPGA`, `VT2710SafeSPIMasterUserFPGA`. |
| **VT2808** (V/I measurement) | 1–8 | `in_adc_voltage_1..8` (µV), `in_adc_current_1..8` (µA), `in_adc_voltage_update(8 DOWNTO 1)`, `in_adc_current_update(8 DOWNTO 1)` | 4 µs update. |
| **VT2812** (analog out) | 1–12 | `out_dac_1..12` (µV) | Range −10 to +28 V. |
| **VT2816** (analog I/O) | 1–16 | `in_adc_1..12`, `in_adc_update(12 DOWNTO 1)`, `out_dac_1..4` (channels 13–16) | For outputs, set CurveType UserFPGA. |
| **VT2848** (48× digital I/O) | 1–48 | `in_signal_1..48`, `out_signal_1..48` | About 1 µs delay. Recommended: inputs on channels 1–16 and outputs on channels 33–48, which are the PWM-capable channels. The output stage (push-pull, high side or low side) and thresholds are still set from CANoe. Example: `VT2848_Crank_Cam_FPGA`. |
| **VT5838** (multi-I/O, FPGA always present) | 1–8 Analog In, 9–22 Analog Out 1–14, 23–38 Digital I/O 1–16 | ADC: `in_adc_1..8` (16-bit, up to 3.2 MHz), `in_adc_data_valid`, `out_adc_sample`. DAC: `out_dac_1..14` (16-bit, up to 2 MHz), `out_dac_conv`, `in_dac_ready`, `in_dac_load`. Digital: `in_digital_1..16`, `out_digital_1..16`, `out_digital_tristate_1..16` ('1' = high-Z). Also `in/out_serial_rs422_1..2` with `out_serial_rs422_enable_1..2`, `in/out_serial_lvds_1..2`, `in/out_application_board_io_*_1..46`, the Ethernet PHY/GMII (`in_eth_gmii_*`, `out_eth_gmii_*`, `out_phy_*`), `in_hw_revision`, two 128 Mbit HyperRAM (the HRAM regions, Avalon/burst interfaces), front-panel LEDs, and IBC+ (`in_ibc_plus_lane_*`, `out_ibc_plus_lane_*`) | `maxWordsPerDirection` is 256. The ADC and DAC run in Manual mode (triggered by signals) or Cyclic mode, set in the project settings. In cyclic mode the ADC data lags by one cycle, and in manual mode you must trigger twice to get the current value. HyperRAM addresses are byte addresses with the lower 2 bits ignored. JTAG and Signal Tap work through the front USB port. Example: `BaseFunctionality`. |
| **VT7900 / VT7900A** (application board carrier) | depends on the board configuration | Depends on the `.bc`/`.bcs` configuration, e.g. I²C, 16-bit data bus, SPI (`out_spi_n_mcs0..3`), `out_dout_0..3`, `in_din_0..3` | Cannot be created through MCP (`canBeCreated: false`); create the project in the FPGA Manager GUI from the board configuration. See the `vt-system-hardware-application-board` skill. |

## Inter Board Communication (IBC)

- Needs a **multi-module project** (GUI only) with at least 2 sub projects, IBC enabled, and one sub project chosen as communication master.
- Signals are 32-bit. Each has exactly one writer and any number of readers, with up to 256 signals. In the HDL they get the suffixes `_in_ibc` or `_out_ibc`.
- The hardware is a ribbon-cable ring: each module's top connector goes to the next module's bottom connector, and the last module closes the ring back to the first.
- Transmission time is at most signals × modules × 1.6 µs. Write at most at 1 MHz and check `in_ibc_outvar_busy`.
- **IBC+** (VT5838 only) is a direct link between two modules. It has up to 4 lanes, at least 500 ns per lane, and allows writes at up to 2 MHz. Status signals: `in_ibc_plus_lane_block_tx_ready` and `in_ibc_plus_lane_error_1..4` (bit 0 = link, bit 1 = version, bit 3 = system id). System ID and interface number must match on both ends.
- Example: `IBCDemo` (master `IBCVT2816`). Over MCP or the CLI, compile and download every sub project `IBCDemo.<Sub>` separately.
