---
name: vt-system-hardware-application-board
description: 'Design and configure custom application boards for the Vector VT7900/VT7900A extension module: PCB constraints, connector pinout rules, supported SPI/I2C/parallel ICs, board configuration (.bc/.bcs) with the VT System Application Board Configurator, EEPROM, CANoe integration, and VT7900A User FPGA modes. Use when someone builds their own VT System module on a VT7900 or configures a VT78xx board.'
argument-hint: 'What should the application board do (ICs, channels, signals)?'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# VT7900 Application Boards

Shared locations, tools and safety rules for all VT System skills: [vts-shared.md](references/vts-shared.md). The VT System Tools are installed in `%ProgramFiles%\Vector Informatik GmbH\Vector VT System Tools\` (it contains `VTSApplicationBoardConfigurator.exe` and the `Help` folder with the manuals).

The **VT7900 / VT7900A** is a carrier module for custom **application boards**. The board plugs onto the VT7900, which provides power, digital, analog, SPI, I²C and parallel-bus interfaces, and the EtherCAT link to CANoe. Vector's own boards (VT78xx, e.g. the VT7820) use the same concept. The manual is `<VT System Tools>\Help\VTSystem_ApplicationBoardDesign_EN.pdf`.

## Workflow

1. **Design the PCB** to the constraints below. Templates are in the CANoe installation's public documents, for example `C:\Users\Public\Documents\Vector\CANoe\<version>\Templates\VTSystem\VT7900_AppBoard_Template` (the manual calls the folder `VTSystem_Templates`): `EAGLE\` (2-layer and 4-layer `ApplicationBoard_*Layers.brd/.sch`, `VectorVT7900.lbr`) and `KiCAD\VT7900_APB_Template\` (4-layer, `VT7900.lib`, `VT7900_APB` footprints and 3D shapes, `readme.txt`).
2. **Create the board configuration** with `VTSApplicationBoardConfigurator.exe` from the VT System Tools. Save it as `.bc` (XML, recommended for version control) or `.bcs` (the binary format stored on the board). Write it to the board EEPROM with *Edit | Write BCS to VT Modules…*. EtherCAT access is exclusive, so CANoe must not use the adapter of the VT System: switch CANoe to another adapter first and restore it afterwards (see [vts-shared.md](references/vts-shared.md), "Freeing the VT System adapter"). `VTSApplicationBoardConfigurator.exe` is in the VT System Tools folder (see [vts-shared.md](references/vts-shared.md)).
3. **Use it in CANoe.** The VT System configuration detects the board and creates the system variables from the EEPROM configuration. Add it with *Add Application-specific Module* and browse the variables in the Symbol Explorer.
4. **Optional (VT7900A): User FPGA.** Enable a user FPGA mode in the configurator, save the `.bc`/`.bcs`, then create a VT7900A project **in the FPGA Manager GUI** from that file. The MCP server cannot create VT7900 projects. Then continue with the `vt-system-hardware-user-fpga` skill for sysvars, VHDL, compiling and downloading.

## PCB and electrical constraints

- **Size:** 160 × 100 mm, component height ≤ 26 mm, 2.54 mm grid. **Connector 1:** 2×40 header. **Connector 2:** 2×26 header.
- **Supplies:**
  - 12 V (10.8–13.2 V, max. 1.8 A) and 3.3 V (max. 1.0 A), **25 W total**.
  - Both are protected only by non-replaceable fuses, so never overload them or feed back noise.
  - Generate a 5 V supply on the board from 12 V if you need one.
- **A 64 Kbit EEPROM (24LC64 or compatible) on I²C bus 0** (SCL0/SDA0, pins 17/19) is **mandatory**, because it holds the board configuration. Use I²C bus 1 for your own peripherals.
- **Logic levels:** 3.3 V TTL, 5 V tolerant inputs. Tie pin 7 ("interface voltage") to 3.3 V or 5 V to match your logic; 5 V enables the level shifters.
- **VT7900 I/O:**
  - DIN0–3 and DOUT0–3, referenced to GND.
  - AIN0–3: 0–3.3 V, 8 bit, 10 kS/s, with sample & hold on ASH0–3.
  - AOUT0–3: 0–3.3 V through 100 kΩ, referenced to AGND.
  - 16 front-panel LEDs.
- **SPI:** 4 active-low chip selects, or up to 15 slaves through a decoder. Add a pull-up on MISO.
- **Parallel bus:** 16-bit data, 5-bit address (32 devices), plus /RESET, /WR, /RD, /PCLK, /CONV, /IRQ0/1, /WAIT, /BUSY and /SIRQ.
- **Pass-through connectors** A and B (10-pin) and C and D (16-pin) are Phoenix MC 1.5/xx-ST-3.81 on the rear, routed to connector 2 and rated ±60 V / 2 A.

## Supported ICs (configurator value types)

| Bus | ICs |
|---|---|
| SPI | LTC2604, ADC121S625, DAC124S085, ADS8329/8330/8331/8332, ADC128S052, and "SPI Processor" (a generic µC SPI interface) |
| I²C | PCA9534, PCA9535, PCA9506 |
| Parallel | AD5344, AD5546, AD5556, AD7656 |
| Other values | Analog (VT7900 AIN/AOUT), Parallel Port, Digital Data Bus, LED, Timestamp, Wait |

## Board configuration model

- **Root:** name, 64 MHz PCLK on/off, piggy display control (DPDATA/DPCLK/DPSTRB), and the read-value update time. The configurator and the manual show it in **ms**, but the `.bc` file stores it in **µs** (`<readValueUpdateTimeUs>100000</readValueUpdateTimeUs>` = 100 ms), so convert when you edit the XML by hand.
- **Example to read:** the Vector VT7820 project in the FPGA Manager workbench has `cfg\VT7820.bc` and `cfg\ApplicationBoardConfig.bcs`. The `.bc` XML starts with `<mdid>` (16 bytes), `version`, `length`, `settings`, `readValueUpdateTimeUs` and the board `name`, followed by `numOfChannels`, `numOfBlocks`, the channels, and the blocks with their typed values (for example a write block with a `BCSWriteI2CPhilipsIOValue` for a PCA9535 and the relay values `RelayADC`, `RelayBreak`, `RelayShort`, `RelaySwitch`).
- **Channels:** the first channel is the module channel, which cannot be renamed or deleted. Add further channels for your functions; they become the `VTS::<Channel>` namespaces.
- **Blocks:** at most **4 read/write blocks in total**. A read block's cycle is `CycleTimePrescaler × update time`.
- **Values:** each value has a type (the IC or value type above), BitLength (1/8/16/32), Bit/ByteOffset, signed/unsigned/float, channel (Line), a name that is unique per channel, and a default value.
- **Scaling:**
  - Analog read: `out = in × Scale + Offset`.
  - Analog write: the value is clamped to min/max, then `out = (in − Offset) / Scale`.
  - Digital values can be inverted per pin.
- **Read from or write to the module:** *Edit | Read BCS from VT Module…* and *Edit | Write BCS to VT Modules…*.

## VT7900A User FPGA modes

| Mode | Pins 23–38 | Interfaces available to the FPGA |
|---|---|---|
| Disabled (default) | Normal VT7900 function | none |
| Mode 1 | SPI / DOUT / DIN | I²C, data bus, SPI, DOUT, DIN (each can be enabled individually) |
| Mode 2 | Data bus | I²C, data bus |

*Update board configuration…* in the FPGA Manager **rewrites the generated code files**, so back up (or commit) the project first.

## Pitfalls

- A missing or empty EEPROM means CANoe cannot identify the board.
- Changing the board configuration changes the system variables. Update CAPL and tests that use `VTS::<Channel>::…`, and re-add the module in the CANoe VT System configuration.
- For Vector boards such as the VT7820, some values must stay consistent. For example, `OutputType` and `RelaySwitch` must always have the same value (see the Vector knowledge base, KB0023603). `OutputType` is 0 = current output, 1 = voltage output (`SensorSelect` 0 to 4 selects none, s-, i-, v-sensor or combined crank and cam shaft). **Before you change either one, deactivate the output (`ActivateOutput` = 0) and open all output relays of that channel.** Otherwise the VT7820 and connected hardware can be damaged.
