# Distributed mode, VT6000, ERT and time synchronization

## Distributed mode (RT server)

- In distributed mode the VT System connects to the **RT server** (a VT6000 real-time PC in the rack, or a VN8900), not to the user PC.
- Use a **separate Ethernet port** on the RT server for the backplane. Sharing it with the PC link costs bandwidth.
- The VT interface selection is saved in the user-computer configuration file. Adjust it again if you run the same configuration without the RT server later.
- Network interfaces (e.g. VN1630) must be connected **directly to the VT6000**. Do the channel mapping on the RT server, e.g. over Remote Desktop.

**VT6000 setup steps:**
1. **Home | Measurement | Vector Tool Platform**: select the device, then *CANalyzer/CANoe | Distributed Mode | RT Server*, then *Configure currently selected device as RT server*.
2. **Home | Hardware | VT System | Configuration**: select the VT6000 adapter that is wired to the backplane, e.g. "Intel® 82574L Gigabit Network Connection".

**Default addressing:**
- The VT6000 is `192.168.100.1` on the host link `192.168.100.x/24`.
- On VT6020 and VT606x the **lower right port** goes to the backplane (`192.168.103.1`).

**The VT6000 is connected, but distributed mode cannot be activated.** Check these causes:
- The RT kernel version differs from the CANoe version.
- Standalone mode is active.
- Another CANoe instance is using the device.
- The RT kernel is not started.

## Standalone mode

- Register waveform and bitstream files as **User Files** (*Options | Extensions | User Files*) so that they are packaged and transferred to the device.
- Offline modules are forced online.
- An RT device with at least 2 CPUs is recommended.

## Extended Real Time (ERT)

- ERT enables cycle times of **200 µs and 500 µs** on the VT1004, VT7001, VT2808, VT2832, VT2816 and VT5838. It is supported on VT606x (and VT6051A/VT6060).
- Activation:
  1. On the device: *VTP | Device Settings | Extended Real Time*. The device reboots.
  2. In CANoe: *File | Options | Extensions | Extended Real Time*.
- Without ERT, cycle times below 1 ms produce notifications 52-0112 / 52-0113.

## Time synchronization

- **Hardware sync** gives the best accuracy. It needs a VT6104, VT6204 or VT7001, or a VN device on a sync party line.
- **Driver-based sync**, configured in the Vector Hardware Manager, is recommended for new setups. All VT network interfaces must support it, which means the B variants (VT6104B, VT6204B, VT6306B).
- Once driver-based sync is used, legacy sync ("Sw Sync Legacy") cannot be configured as well.
- There is **no direct PTP** to the VT System. Bridge through a VN5620 or a similar device.
- VT timestamps come from the VT hardware. In CAPL, `sysGetVariableTimeNS()` returns a value's time on the simulation time base, and `sysGetOrigTimeNS()` returns the raw VT time.
