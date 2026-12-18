---
name: connect-vector-network-devices
description: 'Find Vector network devices (VN, VX, ...). Connect, disconnect and adapt IP addresses. Not for settings of devices or network adapters.'
license: MIT
metadata:
  author: Vector Informatik GmbH
---

# Connect Vector Network Devices

- Vector Hardware Service `<base>` is at `http://localhost:24970` unless the user names another address.
  - No connection to `<base>`: ask the user to install https://vector.com/latest_driver.
- A 404 on a `/v5/` path: read `curl -si <base>/v2/NetworkDevices/Scan` whole; without 5.0 in its header `api-supported-versions` the service has another REST API version.
  - Unless the request already says to try, ask before any further request whether to install the newest driver, naming https://vector.com/latest_driver, or to try the highest version the service has; when trying, use it instead of v5 and report what failed.
- `GET <base>/v5/NetworkDevices/Scan` gives ACTUAL `deviceTypeName`, `serialNumber`, `ipAddress`, `isConnected`
- The scan answer is short: read it whole, also when checking a change, DO NOT FILTER IT.
- A device missing in the scan: name the devices found and ask the user to check power, cable and subnet.
- `POST <base>/v5/NetworkDevices/<'Connect'/'Disconnect'>/<deviceTypeName>/<serialNumber>`
- Send each POST as a command of its own, nothing before or after it, e.g. no `$result =`, no `if`.
- `Connect` only devices with `requiresConnection` true.
- Before `Connect`, check that ACTUAL `ipAddress` lies in the EXPECTED range; if not, change the address first.

# Change Address

- `Invoke-RestMethod <base>/v5/Report | Select-Object -ExpandProperty Content | Select-Object -ExpandProperty Network | ConvertTo-Json -Depth 10` gives the EXPECTED range:

  ```text
  device   = XlDevices where SerialNumber = <serialNumber> and IPAddress = ACTUAL ipAddress
  EXPECTED = DeviceAdapters  where InterfaceIndex in device.DeviceAdapters.$values     → AddressRanges
           + WindowsAdapters where Id in device.WindowsAdapters.$values (ignore case) → Ipv4UnicastAddressRanges
  adapter names (UserName, Description) do not count
  ```

- `POST <base>/v5/NetworkDevices/ChangeAddress/<deviceTypeName>/<serialNumber>/<ip>`
- A VN device that was connected before `ChangeAddress` is disconnected afterwards: `Connect` it again.
- `<ip>` is free in the EXPECTED range, not the adapter's own address.
