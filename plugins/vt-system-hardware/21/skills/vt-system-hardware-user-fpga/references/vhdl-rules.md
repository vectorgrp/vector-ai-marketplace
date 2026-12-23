# User VHDL editing rules

These rules are also returned in the `notes` of `get_project`. They take precedence over this file if they differ.

## Hard rules

1. **Never edit the generated regions** between `-- @CMD=<NAME>START` and `-- @CMD=<NAME>END`, and never remove the markers. The FPGA Manager regenerates them from the project settings on every save or compile. The markers are:
   - `CONSTSSTART/END` (inside `GENERIC`)
   - `SYSVARSTART/END` (sysvar ports)
   - `TIMESTAMPSTART/END`
   - `IBCSTART/END` and `IBCPLUSSTART/END` (the latter on the VT5838)
   - `HRAM0START/END` and `HRAM1START/END` (VT5838)
   - `VT7900VARSTART/END`
   - `MODELRECORDSTART/END` and `MODELMAPSTART/END` (inside the architecture, for HDL Coder or hybrid projects)
2. **Do not add, remove, or rename entity ports, and keep their types.** The fixed ports (clock, reset, and the module I/O such as `out_dac_1`) connect to the base design by name. Sysvar ports are generated, so change them with `set_sysvars`.
3. The entity must stay the **first entity in the file** and must end with `END;` or `END <name>;` at the start of a line.
4. **No comment lines containing `:` inside the port list**, because they are parsed as ports. A comment after a port declaration is fine.
5. Implement the logic in the **architecture**. Put additional entities and packages in separate `.vhd` or `.v` files in the project's `hdl` folder; everything in `hdl` is compiled. **Never edit anything under `quartus\`**: it is generated, and the base design `quartus\HDL\vtpb_dsp_top_enc.vhd` is encrypted, so the RTL Viewer is not available.
6. Keep the entity name the file already uses. Templates declare `ENTITY User`; projects and examples often use `<Project>_GN`.
7. After `set_sysvars` or `start_compile`, **re-read the file**. The generated regions change and line numbers shift.

## Signal conventions

- A sysvar port is named `<sysvar>_ch<channel>` and declared as `std_logic_vector(<bits-1> DOWNTO 0)`. It is `IN` for `canoe_to_fpga` and `OUT` for `fpga_to_canoe`, and it carries the **raw** value; CANoe applies factor and offset. Interpret it with `signed(...)` or `unsigned(...)` from `IEEE.NUMERIC_STD` as the sysvar requires.
- One-bit signals are `std_logic_vector(0 DOWNTO 0)`, not `std_logic`. Assign them as `x(0) <= '1';` or `x <= "1";`.
- Initialise outputs with `:= (OTHERS => '0')`, as the template does.
- Always present:
  - `clk` is 10, 40, or 80 MHz, as set by `fpgaClockMHz`.
  - `areset` and `h_areset` are asynchronous resets, **high-active**.
  - `in_invar_update` (`std_logic`) pulses for one clock when new input values arrive, including new sysvar values from CANoe.
  - `in_timestamp` (`std_logic_vector(63 DOWNTO 0)`) is the current module time.
  - `debug_LED_1..5` drive the module LEDs. They are also available on a 10-pin header (LED n on odd pins, GND on even pins).
- Analog cards have `in_adc_update(n DOWNTO 1)`, which pulses once per new ADC sample of a channel. The VT5838 uses `in_adc_data_valid` instead.
- Custom time stamps: when a sysvar has `timeStampGroup` n, drive `out_time_stamp_group<n>` (uint64, generated in the TIMESTAMP region) to set the time stamp CANoe sees for that group.

## Typical architecture skeleton

```vhdl
ARCHITECTURE rtl OF User IS          -- keep the existing entity name

  -- @CMD=MODELRECORDSTART
  -- @CMD=MODELRECORDEND

  SIGNAL counter : unsigned(31 DOWNTO 0) := (OTHERS => '0');

BEGIN

  -- @CMD=MODELMAPSTART
  -- @CMD=MODELMAPEND

  main : PROCESS (clk, areset)
  BEGIN
    IF (areset = '1') THEN
      counter      <= (OTHERS => '0');
      debug_LED_1  <= (OTHERS => '0');
    ELSIF rising_edge(clk) THEN
      counter      <= counter + 1;
      debug_LED_1  <= std_logic_vector(counter(25 DOWNTO 25));  -- heartbeat
    END IF;
  END PROCESS main;

END ARCHITECTURE rtl;
```

Example of a sysvar in use. The sysvar `AddVoltage` is `canoe_to_fpga`, 32 bit, channel 2, factor 1e-6, so its raw value is in µV. It is added to channel 1's ADC input on a VT1004:

```vhdl
  -- in_adc_1 : int32 in µV (from the module); AddVoltage_ch2 : raw µV (from CANoe)
  add : PROCESS (clk, areset)
  BEGIN
    IF (areset = '1') THEN
      Sum_ch2 <= (OTHERS => '0');                                 -- fpga_to_canoe, 32 bit
    ELSIF rising_edge(clk) THEN
      IF in_adc_update(1) = '1' THEN
        Sum_ch2 <= std_logic_vector(signed(in_adc_1) + signed(AddVoltage_ch2));
      END IF;
    END IF;
  END PROCESS add;
```

## Design advice

- Register all outputs, and synchronise asynchronous inputs (`in_signal_*`, `in_digital_*`) with two flip-flops before edge detection.
- Use `in_invar_update` or `in_adc_update(n)` as clock enables instead of deriving new clocks. Never generate clocks from logic.
- Counters for time measurement: at 80 MHz, 1 tick is 12.5 ns, and a 32-bit counter overflows after about 53.7 s.
- If Quartus reports that timing is not met, pipeline the long combinational paths or lower the clock. Experienced users can also change the fitter seed or use Design Space Explorer II in Quartus (open `quartus\SYN\*.qpf`), but the final image must still be built and downloaded by the FPGA Manager.
