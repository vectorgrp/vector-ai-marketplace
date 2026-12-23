# `.vtcfg` file format

The `.vtcfg` is a YAML file that stores the VT System configuration of a CANoe configuration. It sits next to the `.cfg` and has the same base name.

- **Schema:** `${envCANoe_InstallDir64}\Schemas\vtcfg.yaml-schemas\vtcfg-schema.json`. The folder next to it holds one sub schema per older format version. **The root file accepts only one `version` value, the newest one the installation supports.** A file that CANoe wrote with `version: 19.0.0` therefore fails the root schema, although it is valid. If your editor reports a version error, validate against the sub schema that matches the file's version instead. `sysvar-filter` exists only in `v20.2.0/`; the older sub schemas reject it. The skill's examples (minimal example, start values, constraints including `forbidden`, VT2710/VT5201/VT6306 settings, `sysvar-filter`) were checked against `v20.2.0/`, and a file that CANoe wrote with `version: 19.0.0` was checked against `v19.0.0/`.
- **`version`:** a string such as `19.0.0`, `20.0.0` or `20.2.0` (the schema compares it as a string; the CANoe help examples write `version: 19`). Keep the version the file already has. CANoe rewrites the file when it saves it, and it may change the version: a hand-written `20.2.0` file without 20.2-only features (such as `sysvar-filter`) came back as `19.0.0` from CANoe. Modules that CANoe adds get `interface` (and `mdid` for application boards such as the VT7820 on a VT7900), and default names like `VT6104_1` and `VT6104_1_Ch1`.
- **Editing:** only edit the file while the configuration is not loaded in CANoe, because CANoe overwrites the file on save.

## Top level

```yaml
version: 20.2.0
modules:            # list, in rack order (backplane connected to the PC first, slot order)
  - ...
sysvar-filter:      # optional (20.2+): which value updates are forwarded to the measurement
  ...
vts-control-window: # optional, internal GUI settings (flip-rack-order, serialized-config) - leave untouched
  flip-rack-order: true
```

## Module

```yaml
  - type: 1004                 # module type number = product number without letters (1004, 1104, 2004, 2516, 2710,
                               # 2808, 2812, 2816, 2820, 2828, 2832, 2848, 5201, 5838, 6104, 6204, 6306, 7001, 7101, 7900)
    interface: 5               # firmware interface version (written by CANoe from the scanned hardware; keep it)
    vdid: 947263be...          # optional: identifies a User FPGA / application-specific variant (written by CANoe - keep it)
    mdid: ...                  # optional: module description id (application-specific modules)
    module-channel:
      name: Load               # module namespace -> VTS::Load::<Value>
      comment: Rack 1 slot 2
      start-state-enabled: true
      start-values: [...]      # same format as channel start values
      active-values: [...]     # module-level measurement values (e.g. Trigger1Event)
    channels:                  # one entry per hardware channel, in channel order (1..n)
      - name: Load_Ch1         # channel namespace -> VTS::Load_Ch1::<Value>
        comment: Low beam left
        active-values:
          - name: Avg
            cycle-time: 100ms          # units: s, ms, us, ns
            integration-time: 10ms     # only for averaging values (Avg, RMS, AvgVoltage, ...)
          - name: PWMFreq
            cycle-time: 100ms
        start-state-enabled: true      # start values are only applied if true
        start-values:
          - name: RelayOrgLoad
            value: 1
    constraints: [...]
    gui-labels: [...]          # CANoe DE only: labels in VT System Control
    module-specific-settings: {...}
```

- **Names** must match `^[a-zA-Z_][0-9a-zA-Z_]*$` and be unique across all module and channel names of the VT System.
- **Channel list:** list every hardware channel, including unused ones, so that the index matches the hardware channel number.
- **`interface` values seen on real hardware** (written by *Adapt to Connected Modules*): VT7001A `3`, VT7900 with a VT7820 board `2` (plus `mdid`). The CANoe help examples use `5` for a VT1004 and `6` for a VT2710. A hand-written file without `interface` loaded fine in CANoe; whether such a module is accepted against the real hardware at measurement start was not tested. Let CANoe write the value by adapting to the rack.
- **Changing a type** or leaving out `interface` or `vdid` usually makes the module mismatch the hardware. Prefer letting CANoe create modules (*Adapt to Connected Modules*) and only rename them or add values and settings afterwards.

### Start values

Start values are applied at measurement start when `start-state-enabled: true`. Besides plain system variables such as relays, voltages and frequencies, they also accept **mode settings** that are otherwise set with functions. Examples from Vector's `VT2848CrankCam` sample:

```yaml
      - name: VT2848_Ch47_Crank
        start-state-enabled: true
        start-values:
          - name: OutputMode           # eVTS2848OutputMode: 3 = PushPull
            value: 3
          - name: WaveForm             # curve type: 3 = BitStream
            value: 3
          - name: BitstreamFile        # relative to the configuration
            value: Docs\crank.txt
          - name: WFTimeIncrement
            value: 0.00005
          - name: StartStimulation
            value: 1
```

The easiest way to get correct start-value names for a module is to set the state in **VT System Control** (Hardware tab), save it as start state, and read the resulting `.vtcfg`.

### Constraints

```yaml
    constraints:
      - value: RelayBusBar1A          # the relay value that is constrained
        channel: 1                    # channel number 1..n (0 = module channel)
        conditions:
          - operation: close          # open | close | configured
            sysvar: VTS::VT2004_1_Ch1::RelayBusBar2B
            operator: equal           # less-than | less-or-equal | equal | not-equal | greater-than |
                                      # greater-or-equal | open | close | forbidden | configured
            operand: 0
```

Read this as: "RelayBusBar1A of channel 1 may only be closed while `VTS::VT2004_1_Ch1::RelayBusBar2B == 0`". Constraints are checked only when the relay is about to switch.

Only `operator` is required. With `operator: forbidden` omit `sysvar` and `operand`: the operation is never allowed. `operand` is a number.

```yaml
      - value: RelaySwapBusBar1A
        channel: 0                    # module channel
        conditions:
          - operation: open
            operator: forbidden       # RelaySwapBusBar1A may never be opened
```

### Module-specific settings

| Setting | Module | Values |
|---|---|---|
| `supply-voltage`, `supply-voltage-lvds`, `supply-voltage-lvds-enabled` | VT2710 | number (V), bool |
| `lvds-connector-usage-1/2` | VT2710 | `fpga` \| `canoe` |
| `connectors[]` → `supply-mode` (`internal`\|`external`), `int-to-ext` (bool), `pins[]` → `dio-direction` (`input`\|`output`\|`mixed`), `used-for` (`spi`\|`i2c`\|`dio`\|`rs232`\|`rs485`\|`uart`\|`fpga`), `user-fpga-mode` (`din`\|`dout`\|`i2c`\|`rs232`\|`rs485`) | VT2710 | |
| Each connector needs `supply-mode`, `int-to-ext` and `pins`; each pin needs `dio-direction`, `user-fpga-mode` and `used-for` (all required by the schema) | VT2710 | |
| `smart-charging-mode` | VT5201 | `evse` \| `ev` \| `legacy` (changes the variable names) |
| `piggy-type` | VT6306 | `none` \| `psi5-sent` \| `eth-100-base-t1` \| `eth-1000-base-t1` |

## System variable filter (CANoe 20 SP2 and later)

The filter reduces the load on the measurement by forwarding value updates of VT System variables selectively:

```yaml
sysvar-filter:
  active: true
  default-filter-type: pass-on-change      # pass-on-update | pass-on-change | stop | default
  pass-on-update:                          # always forwarded
    - VTS::Digital_Ch1::Bits
  pass-on-change:                          # forwarded only when the value changes
    - VTS::Load_Ch1::Avg
  variable-delta:                          # pass-on-change threshold per variable
    VTS::Load_Ch1::Avg: 0.05
  stop:                                    # never forwarded
    - VTS::GPAnalog_Ch1::AvgCurrent
  global-filter:                           # overrides all per-variable settings while active
    active: false
    filter-type: pass-on-update
```

Be careful with `pass-on-change` on variables that tests wait on with `TestWaitForSignalMatch` or `on sysvar_update`, because unchanged updates no longer arrive.

## Minimal example (power + load + stimulation)

```yaml
version: 20.2.0
modules:
  - type: 7001
    module-channel:
      name: Power
    channels:                  # VT7001 channel order: OUT1, OUT2, internal supply, supply 1, supply 2
      - name: Clamp30          # OUT1
        active-values:
          - name: AvgVoltage
            cycle-time: 100ms
            integration-time: 10ms
          - name: AvgCurrent
            cycle-time: 100ms
            integration-time: 10ms
      - name: Clamp15          # OUT2
      - name: Power_SupInt
      - name: Power_Sup1
        active-values:
          - name: ActVoltage
            cycle-time: 100ms
      - name: Power_Sup2
  - type: 1004
    module-channel:
      name: Load
    channels:
      - name: LowBeamLeft
        active-values:
          - name: Avg
            cycle-time: 100ms
            integration-time: 10ms
          - name: PWMDC
            cycle-time: 100ms
      - name: LowBeamRight
      - name: Load_Ch3
      - name: Load_Ch4
  - type: 2004
    module-channel:
      name: Stim
    channels:
      - name: LightSwitch
      - name: AmbientLightSensor
      - name: Stim_Ch3
      - name: Stim_Ch4
```

The channel order and count for each module type (VT7001: OUT1, OUT2, internal supply, supply 1, supply 2, as in the example above) are shown in the configuration dialog. Before relying on a hand-written channel list, compare it with a configuration that CANoe generated for the same module type. The module and channel layout per type is in the `vt-system-hardware-module-reference` skill.
