# Ethernet and `ethernetPacket`

CAPL has two distinct Ethernet worlds. Pick the right one before writing code:

| I want to... | Use | Section |
|---|---|---|
| Pass a just-received frame on unchanged | `output(this)` in `on ethernetPacket` | Forwarding |
| Build a raw L2 frame (set MAC/type/payload, send) | `ethernetPacket` + `.SetData` + `output` | Build a packet |
| Build an IP/UDP/TCP frame and send it | `ethernetPacket` + `.<proto>.Init()` + `CompletePacket()` + `output` | Layer model / Build |
| Read fields of a received frame | `this.<proto>.<field>` after `IsAvailable()` | Read fields |
| React to link up/down or bad frames | `on ethernetStatus` / `on ethernetErrorPacket` | Events |
| Act as a UDP/TCP socket endpoint (talk to a real stack) | `Udp*`/`Tcp*` socket API + `On*` callbacks | Sockets |

Key distinction: `ethernetPacket` crafts/inspects frames on the wire. The socket API (`UdpOpen`, `TcpConnect`, ...) drives CANoe's TCP/IP stack and is **asynchronous** -- results arrive in `On*` callbacks, never as a blocking return value.

## The `ethernetPacket` protocol-layer model

An `ethernetPacket` is a stack of protocol layers reached through sub-objects. Source: `Ethernet CAPL Functions`, `ethernetPacket Selectors`.

| Sub-object | Layer | Typical fields |
|---|---|---|
| `pkt.eth` | L2 Ethernet | (frame header) |
| `pkt.ipv4` / `pkt.ipv6` | L3 IP | `source`, `destination` (address fields) |
| `pkt.udp` / `pkt.tcp` | L4 transport | `source`, `destination` (ports) |

Each layer offers the same method family (Source: `Ethernet CAPL Functions` methods table):

| Call | Meaning |
|---|---|
| `pkt.<proto>.Init()` | Add + default-initialize this layer (auto-adds lower layers). |
| `pkt.<proto>.IsAvailable()` | Returns `1` if the layer is present, else `0`. Guard reads with this. |
| `pkt.<proto>.SetData(offset, src, len)` | Write payload bytes of the layer. |
| `pkt.<proto>.GetData(...)` | Copy payload bytes out. |
| `pkt.<proto>.ResizeData(n)` | Set payload length to `n` bytes. |
| `pkt.<proto>.<field>` | Read/write an **integer** header field (e.g. `udp.source`). |
| `pkt.<proto>.byteLength` | Read-only payload length of the layer in bytes (`0` if the layer is absent). |
| `pkt.<proto>.<accessor>(i)` | Read a value at byte offset `i` in the layer payload (see accessor table below). |
| `pkt.<proto>.<field>.ParseAddress("...")` | Set an IPv4/IPv6/MAC address field from a string. |
| `pkt.CompletePacket()` | Recompute all lengths + checksums. Call once, after the layers are filled, before `output`. |

Payload accessors take a 0-based byte offset (index `0` = first byte of the layer payload) and return that type at the offset (Source: `ethernetPacket Selectors: <protocol>.byte/word/dword/qword/char/int/long/int64`):

| Accessor | Returns | Accessor | Returns |
|---|---|---|---|
| `.Byte(i)` | `byte` (unsigned 8) | `.Char(i)` | `char` (signed 8) |
| `.Word(i)` | `word` (unsigned 16) | `.Int(i)` | `int` (signed 16) |
| `.DWord(i)` | `dword` (unsigned 32) | `.Long(i)` | `long` (signed 32) |
| `.QWord(i)` | `qword` (unsigned 64) | `.Int64(i)` | `int64` (signed 64) |

Index guard: reading at an `i` past the payload (or on an absent layer) **stops the measurement with a runtime error**. Gate every read with `IsAvailable()` and `i < <proto>.byteLength` (e.g. `if (this.udp.IsAvailable() && this.udp.byteLength >= 2) ... this.udp.Word(0)`).

`Init()` semantics (Source: `ethernetPacket::protocol::Init`): initializing a layer **auto-adds the layers below it** (e.g. `pkt.udp.Init()` also creates the IPv4 header), and **removes any layers above it**. For a non-default stack (UDP over IPv6) call `Init()` low-to-high: `pkt.ipv6.Init(); pkt.udp.Init();`.

## Forwarding a received packet

In an `on ethernetPacket` handler that should pass the received frame on, mutate `this` and call `output(this)` -- do **not** build a new packet:

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
on ethernetPacket *
{
  output(this);   // forward the received frame; `this` is the just-received packet
}
```

`output(this)` is only required in a CAPL node sitting in the **measurement-setup evaluation branch** (such nodes block bus traffic by default). Simulation nodes do not need it. Source: `on ethernetPacket`.

Construct a *new* `ethernetPacket` only when the request explicitly needs an independent packet (set the L2/L3 fields and call `CompletePacket()` before `output`).

## Build a packet: `Init` -> set fields -> `CompletePacket` -> `output`

This is the lifecycle for an IP/UDP/TCP frame. `Init()` and `CompletePacket()` are a matched pair.

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
// Build a UDP-over-IPv4 packet from scratch and send it.
on key 'b'
{
  ethernetPacket pkt;
  char payload[6] = "Hello";

  // Init(udp) auto-adds the underlying IPv4 header. Init from lowest to
  // highest only when you need a non-default stack (e.g. ipv6 then udp).
  pkt.udp.Init();

  // L3 addresses via ParseAddress on the address field
  pkt.ipv4.source.ParseAddress("192.168.1.1");
  pkt.ipv4.destination.ParseAddress("192.168.1.255");

  // L4 ports are plain integer selectors
  pkt.udp.source      = 40001;
  pkt.udp.destination = 40002;

  // payload of the UDP layer
  pkt.udp.SetData(0, payload, elcount(payload));

  // CompletePacket() recomputes lengths + checksums for every layer present.
  // Mandatory after Init()/SetData() and before output().
  pkt.CompletePacket();
  output(pkt);
}
```

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
// WRONG: Init() without CompletePacket(): lengths/checksums are stale,
// the frame is malformed on the wire.
on key 'x'
{
  ethernetPacket pkt;
  pkt.udp.Init();
  pkt.udp.SetData(0, "Hi", 2);
  output(pkt);            // WRONG: missing pkt.CompletePacket() before output
}
```

Rule: if you call any `<proto>.Init()`, you **must** call `pkt.CompletePacket()` before `output`. If you never call `Init()` (a hand-built raw L2 frame via `SetData`/header selectors only), `CompletePacket()` is not required.

### `SetData` forms

`SetData` writes payload bytes. Available forms (Source: `ethernetPacket::SetData`; signature listing, not runnable code):

```text
word ethernetPacket.SetData(word offset, char source[], word length);
word ethernetPacket.SetData(word offset, byte source[], word length);
word ethernetPacket.SetData(word offset, struct * source);
word ethernetPacket.SetData(word offset, sysvarStruct source);
word ethernetPacket.SetData(char protocol[], char field[], char data[], word length);
word ethernetPacket.SetData(char protocol[], char field[], byte data[], word length);
```

Raw-payload example (no protocol layers):

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
ethernetPacket pkt;
char data[17] = "This is my data!";
pkt.SetData(0, data, strlen(data) + 1);  // set payload bytes
```

The same `SetData(offset, src, len)` form exists on each layer object, e.g. `pkt.udp.SetData(0, buffer, len)` writes the UDP payload (see the build example above).

## Read fields of a received packet

Accessing a protocol or field that is **not present stops the measurement with a runtime error**. Always gate access with `IsAvailable()`. Source: `ethernetPacket::protocol::IsAvailable`, `ethernetPacket Selectors`.

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
// Read fields from a received packet.
on ethernetPacket *
{
  ip_Endpoint epSrc, epDst;
  char strSrc[60], strDst[60];
  word destPort;
  long rSrc, rDst;

  // integer protocol fields: direct selector (only after IsAvailable())
  if (this.udp.IsAvailable())
  {
    destPort = this.udp.destination;
    write("UDP dest port = %d", destPort);

    // payload bytes of a layer: .Byte(i)/.Word(i)/.DWord(i)/...
    if (this.udp.byteLength >= 2)
      write("first UDP payload word = 0x%04X", this.udp.Word(0));
  }

  // source/destination IP+port together via endpoints.
  // GetSource/DestinationIPEndpoint need IP *and* transport: guard both layers,
  // then check the return (0 ok, -1 no IPv4/IPv6, -2 no UDP/TCP) before printing.
  if ((this.ipv4.IsAvailable() || this.ipv6.IsAvailable())
      && (this.udp.IsAvailable() || this.tcp.IsAvailable()))
  {
    rSrc = this.GetSourceIPEndpoint(epSrc);
    rDst = this.GetDestinationIPEndpoint(epDst);
    if (rSrc == 0 && rDst == 0)
    {
      epSrc.PrintEndpointToString(strSrc);
      epDst.PrintEndpointToString(strDst);
      write("from %s to %s", strSrc, strDst);
    }
    else
      write("endpoint read failed (src=%d, dst=%d)", rSrc, rDst);
  }
}
```

```capl
// WRONG: reading a field without IsAvailable(): if the packet has no UDP
// layer, this stops the measurement with a runtime error.
on ethernetPacket *
{
  word p;
  p = this.udp.destination;   // WRONG: no this.udp.IsAvailable() guard
  // (must be declare-then-assign: a selector cannot be read in a declaration's initializer)
}
```

Address-only access uses `this.GetSourceIPAddress(addr)` / `this.GetDestinationIPAddress(addr)`, which write into an `ip_Address` out-parameter and return `0` on success:

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
on ethernetPacket *
{
  ip_Address addressSrc, addressDst;
  long resultSrc, resultDst;

  resultSrc = this.GetSourceIPAddress(addressSrc);      // stores src into addressSrc; 0 = success
  resultDst = this.GetDestinationIPAddress(addressDst); // stores dst into addressDst; 0 = success

  if (resultSrc != 0 || resultDst != 0)
  {
    write("Failed to read IP addresses (src=%d, dst=%d)", resultSrc, resultDst);
    return;
  }
}
```

Field-type rule (Source: `ethernetPacket Selectors`): integer header fields use the `.<proto>.<field>` selector; non-integer fields use `GetData`/`SetData`. Bit width rounds up to the next CAPL type (a 4-bit field is a `byte`, a 12-bit field is a `word`).

## Ethernet events

| Event | Fires when | Key `this` selectors |
|---|---|---|
| `on ethernetPacket` | valid frame received | `this.<proto>.*`, `this.msgChannel`, `this.Length` |
| `on ethernetErrorPacket` | frame with CRC/length error | `this.ErrorCode`, `this.FCS`, `this.msgChannel` |
| `on ethernetStatus` | link up/down change | `this.status` (0 down / 1 up), `this.bitrate`, `this.msgChannel` |

The address (filter) form is **per event** -- do not copy one event's form to another. The packet events take a trailing `.*` on the network form; `on ethernetStatus` does **not** (it is a link-state event, not packet-filtered). Form 2 (`msgChannel<X>.*`) is documented "not recommended for network-based access"; prefer form 3. Sources: `on ethernetPacket`, `on ethernetErrorPacket`, `on ethernetStatus`.

| Event | any (form 1) | channel (form 2, not recommended) | network (form 3, preferred) |
|---|---|---|---|
| `on ethernetPacket` | `on ethernetPacket *` | `on ethernetPacket msgChannel1.*` | `on ethernetPacket ethernetPort::Ethernet1::HU.*` |
| `on ethernetErrorPacket` | `on ethernetErrorPacket *` | `on ethernetErrorPacket msgChannel1.*` | `on ethernetErrorPacket ethernetPort::Ethernet1::HU.*` |
| `on ethernetStatus` | `on ethernetStatus *` | `on ethernetStatus msgChannel1.*` | `on ethernetStatus ethernetPort::Ethernet1::HU` *(no `.*`)* |

```capl
// Link status changes
on ethernetStatus *
{
  if (this.status == 1)
    write("Eth%d link up, %d kbit/s", this.msgChannel, this.bitrate);
  else
    write("Eth%d link down", this.msgChannel);
}

// Erroneous packets (CRC / length errors) arrive here, not in on ethernetPacket
on ethernetErrorPacket *
{
  write("Eth%d error packet, ErrorCode=%d", this.msgChannel, this.ErrorCode);
}
```

## TCP/IP socket constants

The socket API uses `dword` socket handles and reports errors with Winsock-style values. The names `INVALID_SOCKET`, `SOCKET_ERROR`, `WSA_INVALID_PARAMETER`, and `WSA_IO_PENDING` are **not** predefined CAPL constants -- define them as `const` in `variables {}` before you reference them:

```capl
variables
{
    const dword INVALID_SOCKET        = 0xFFFFFFFF;  // invalid socket handle (~0)
    const long  SOCKET_ERROR          = -1;          // generic Winsock socket-error return
    const long  WSA_INVALID_PARAMETER = 87;          // Winsock invalid-parameter error code
    const long  WSA_IO_PENDING        = 997;         // async operation in progress (NOT an error)
}
```

Note: a global variable's initializer cannot reference another global (even a `const`). Initialize socket-handle variables to the literal `0xFFFFFFFF`, not to `INVALID_SOCKET`:

```capl
// CORRECT
dword gSocket = 0xFFFFFFFF;  // = INVALID_SOCKET
// WRONG: initializer may not reference another variable in variables{}
// dword gSocket = INVALID_SOCKET;
```

## Sockets are asynchronous (callbacks, not blocking)

`UdpReceiveFrom`/`TcpReceive`/`TcpConnect` do **not** return the data or wait for completion. They start the operation and return `SOCKET_ERROR (-1)`; the real outcome is delivered later to the matching `On*` callback (only if that callback is implemented in the **same** CAPL program). After a receive completes you must **re-arm** by calling receive again inside the callback. Source: `UdpReceiveFrom`, `TcpReceive`, `TcpConnect`.

The error-check idiom: `-1` is normal for async -- only treat it as a failure when the specific error is not the "pending" code.

| Function | "in progress, not an error" code |
|---|---|
| `UdpReceiveFrom` / `TcpReceive` / `TcpSend` / `UdpSendTo` | `WSA_IO_PENDING (997)` |
| `TcpConnect` | `WSAEWOULDBLOCK (10035)` |

**Sends (`UdpSendTo` / `TcpSend`) have a three-way return** -- they do **not** always go async, so do not discard their result (Source: `UdpSendTo`, `TcpSend`):

| Return | Meaning | Callback |
|---|---|---|
| `0` | sent **synchronously** (completed immediately) | `OnUdpSendTo` / `OnTcpSend` **NOT** called |
| `SOCKET_ERROR (-1)` **and** `IpGetLastSocketError == WSA_IO_PENDING (997)` | sending asynchronously, in progress | `OnUdpSendTo` / `OnTcpSend` called on completion |
| any other code | send **failure** | -- |

Because the `0` path skips the callback, any post-send logic placed in `OnTcpSend`/`OnUdpSendTo` must also be reachable on the synchronous path: move it to a function both call, or call the callback explicitly. Source: `TcpSend` ("you must relocate the code in OnTcpSend to a function or call up OnTcpSend explicitly").

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
variables
{
  const long SOCKET_ERROR   = -1;    // generic Winsock socket-error return
  const long WSA_IO_PENDING = 997;   // async operation in progress (NOT an error)
}

// Three-way send check (UDP shown; TcpSend is identical minus the address/port args).
void sendDatagram(dword socket, dword addr, dword port, char data[], dword len)
{
  long res;
  res = UdpSendTo(socket, addr, port, data, len);
  if (res == 0)
    sendDone(socket);     // sync success: OnUdpSendTo will NOT fire -- handle it here
  else if (res == SOCKET_ERROR && IpGetLastSocketError(socket) == WSA_IO_PENDING)
    ; // async: OnUdpSendTo fires on completion
  else
    write("send failed, err=%d", IpGetLastSocketError(socket));
}

// post-send logic lives in one place so BOTH the sync (0) and async paths reach it
void sendDone(dword socket)
{
  write("send complete on socket %u", socket);
}

void OnUdpSendTo(dword socket, long result, dword address, dword port, char buffer[], dword size)
{
  sendDone(socket);       // async completion path
}
```

### UDP socket API (connectionless)

Decision: UDP = `UdpOpen` -> `UdpSendTo` / `UdpReceiveFrom`, results in `OnUdpReceiveFrom`. The function-style API below uses `dword` handles; an object-style API on the `UdpSocket` type also exists (see data-types-reference.md).

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
variables
{
  const dword INVALID_SOCKET        = 0xFFFFFFFF;  // invalid socket handle (~0)
  const long  SOCKET_ERROR          = -1;          // generic Winsock socket-error return
  const long  WSA_INVALID_PARAMETER = 87;          // Winsock invalid-parameter error code
  const long  WSA_IO_PENDING        = 997;         // async operation in progress (NOT an error)

  dword gUdpSocket = 0xFFFFFFFF;  // = INVALID_SOCKET; literal required (cannot reference a const here)
  char  gRxBuffer[1500];
}

// Call this from on preStart / on start. Socket I/O is asynchronous: the
// payload is delivered to OnUdpReceiveFrom, never as a UdpReceiveFrom return value.
void setupUdp()
{
  long res;

  // 1) open + implicit bind to local port 40001 (address 0 = any adapter)
  gUdpSocket = UdpOpen( 0, 40001 );
  if (gUdpSocket == INVALID_SOCKET)
  {
    write("UdpOpen failed, err=%d", IpGetLastError());
    return;
  }

  // 2) send a datagram (fire-and-forget here; for the 0/-1+pending/error
  //    three-way check and OnUdpSendTo handling see the send pattern above)
  UdpSendTo( gUdpSocket, IpGetAddressAsNumber("192.168.0.2"), 40002, "Hello", 5 );

  // 3) arm the first asynchronous receive
  res = UdpReceiveFrom( gUdpSocket, gRxBuffer, elcount(gRxBuffer) );
  if (res == SOCKET_ERROR && IpGetLastSocketError(gUdpSocket) != WSA_IO_PENDING)
    write("UdpReceiveFrom failed, err=%d", IpGetLastSocketError(gUdpSocket));
}

void OnUdpReceiveFrom( dword socket, long result, dword address, dword port, char buffer[], dword size )
{
  if (result == 0)
  {
    write("UDP rx %d bytes from port %d", size, port);
    // re-arm: without this you receive exactly one datagram
    UdpReceiveFrom( socket, gRxBuffer, elcount(gRxBuffer) );
  }
}
```

```capl
// requires: Ethernet/TCP-IP CANoe context + a gUdpSocket from the block above
// WRONG: treating UdpReceiveFrom as blocking. It returns -1 immediately;
// `buffer` is NOT filled here. The data only arrives in OnUdpReceiveFrom.
void wrongReceive()
{
  char buffer[1500];
  UdpReceiveFrom(gUdpSocket, buffer, elcount(buffer));
  write("got: %s", buffer);   // WRONG: buffer is empty; no callback used
}
```

### TCP socket API (connection-based)

Decision tree:
- **Client**: `TcpOpen` -> `TcpConnect` -> (`OnTcpConnect`) -> `TcpSend` / `TcpReceive` -> (`OnTcpReceive`).
- **Server**: `TcpOpen` -> `TcpListen` -> (`OnTcpListen`) -> `TcpAccept` (new connected socket) -> `TcpReceive` -> (`OnTcpReceive`).

Server side:

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
variables
{
  const dword INVALID_SOCKET = 0xFFFFFFFF;  // invalid socket handle (~0)
  const long  SOCKET_ERROR   = -1;          // generic Winsock socket-error return
  const long  WSA_IO_PENDING = 997;         // async operation in progress (NOT an error)
  const dword LISTEN_PORT    = 40000;

  dword gListenSocket = 0xFFFFFFFF;  // = INVALID_SOCKET
  dword gConnSocket   = 0xFFFFFFFF;  // = INVALID_SOCKET
  char  gRxBuffer[1500];
}

// --- SERVER: open -> listen; accept happens in OnTcpListen ---
void startServer()
{
  gListenSocket = TcpOpen( 0, LISTEN_PORT );   // bind to local port, any address
  if (gListenSocket == INVALID_SOCKET)
  {
    write("TcpOpen failed, err=%d", IpGetLastError());
    return;
  }
  if (TcpListen(gListenSocket) != 0)
    write("TcpListen failed, err=%d", IpGetLastSocketError(gListenSocket));
}

void OnTcpListen( dword socket, long result )
{
  long res;
  // a client is connecting: accept it, producing a NEW connected socket
  gConnSocket = TcpAccept(socket);
  if (gConnSocket == INVALID_SOCKET)
  {
    write("TcpAccept failed, err=%d", IpGetLastSocketError(socket));
    return;
  }
  // arm the first receive on the connected socket
  res = TcpReceive(gConnSocket, gRxBuffer, elcount(gRxBuffer));
  if (res == SOCKET_ERROR && IpGetLastSocketError(gConnSocket) != WSA_IO_PENDING)
    write("TcpReceive failed, err=%d", IpGetLastSocketError(gConnSocket));
}

void OnTcpReceive( dword socket, long result, dword address, dword port, char buffer[], dword size )
{
  // peer-close idiom: result==0 AND size==0 means the peer closed the connection
  if (result == 0 && size == 0)
  {
    TcpClose(socket);
    return;
  }
  if (result == 0)
  {
    write("TCP rx %d bytes", size);
    TcpReceive(socket, gRxBuffer, elcount(gRxBuffer));  // re-arm
  }
}
```

Client side (open -> connect; act on the result in `OnTcpConnect`):

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
variables
{
  const dword INVALID_SOCKET = 0xFFFFFFFF;  // invalid socket handle (~0)
  const long  SOCKET_ERROR   = -1;          // generic Winsock socket-error return
  const long  WSA_IO_PENDING = 997;         // async operation in progress (NOT an error)
  const long  WSAEWOULDBLOCK = 10035;       // non-blocking connect in progress (NOT an error)

  dword gClientSocket = 0xFFFFFFFF;  // = INVALID_SOCKET
  char  gRxBuffer[1500];
}

// --- CLIENT: open -> connect; connection result arrives in OnTcpConnect ---
void connectClient()
{
  long res;
  gClientSocket = TcpOpen( 0, 0 );   // address + port wildcards; dynamic local port
  if (gClientSocket == INVALID_SOCKET)
  {
    write("TcpOpen failed, err=%d", IpGetLastError());
    return;
  }
  res = TcpConnect( gClientSocket, IpGetAddressAsNumber("192.168.0.2"), 40000 );
  // connect is async: SOCKET_ERROR with WSAEWOULDBLOCK just means "in progress"
  if (res == SOCKET_ERROR && IpGetLastSocketError(gClientSocket) != WSAEWOULDBLOCK)
    write("TcpConnect failed, err=%d", IpGetLastSocketError(gClientSocket));
}

void OnTcpConnect( dword socket, long result )
{
  long res;
  if (result != 0)
  {
    write("connect failed, result=%d", result);
    return;
  }
  // connected: send and arm receive (TcpSend shown fire-and-forget; for the
  // 0/-1+pending/error three-way check and OnTcpSend handling see the send pattern above)
  TcpSend( socket, "ping", 4 );
  res = TcpReceive( socket, gRxBuffer, elcount(gRxBuffer) );
  if (res == SOCKET_ERROR && IpGetLastSocketError(socket) != WSA_IO_PENDING)
    write("TcpReceive failed, err=%d", IpGetLastSocketError(socket));
}
```

Note: `OnTcpReceive` can be re-entered recursively (each `TcpReceive` may complete synchronously and call back). Mark any local you still use after `TcpReceive` with the `stack` keyword. Source: `OnTcpReceive`.

## Address helpers and error reporting

Convert between address strings and the numeric form the socket functions expect, and turn Winsock error codes into text. Source: `IpGetAddressAsNumber`, `IpGetAddressAsString`, `IpGetLastSocketError(AsString)`.

| Call | Returns / writes |
|---|---|
| `IpGetAddressAsNumber("1.2.3.4")` | `dword` numeric IPv4 (network order); `0xFFFFFFFF` on bad string |
| `IpGetAddressAsString(num, buf, count)` | writes dot-notation into `buf`; `0` on success |
| `IpGetAddressAsArray("::", buf16)` | writes a 16-byte IPv6 address (incl. wildcard) |
| `IpGetLastSocketError(socket)` | last Winsock error code for that socket |
| `IpGetLastSocketErrorAsString(socket, buf, count)` | writes the error message text into `buf` |
| `IpGetLastError()` | last error for a failed `*Open` (no socket handle yet) |

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
variables
{
  const dword INVALID_SOCKET = 0xFFFFFFFF;  // = ~0
  const long  SOCKET_ERROR   = -1;
  dword gSocket = 0xFFFFFFFF;  // = INVALID_SOCKET
}

void addressHelpers()
{
  dword numAddr;
  char  strAddr[16];      // IPv4 dot-notation buffer
  char  errMsg[255];

  // string "1.2.3.4" -> numeric (network byte order)
  numAddr = IpGetAddressAsNumber("192.168.0.10");

  // numeric -> string (back into a buffer; result 0 == success)
  IpGetAddressAsString(numAddr, strAddr, elcount(strAddr));
  write("addr = %s", strAddr);

  // human-readable socket error text
  if (gSocket != INVALID_SOCKET)
  {
    IpGetLastSocketErrorAsString(gSocket, errMsg, elcount(errMsg));
    write("last socket error: %s", errMsg);
  }
}
```

## Multicast and socket options

To receive multicast, join the group **after** opening the socket (`ifIndex` is 1-based). To send multicast first call `IpSetMulticastInterface`. Tune socket behavior with `IpSetSocketOption` / `IpGetSocketOption`. Source: `IpJoinMulticastGroup`.

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
variables
{
  const dword INVALID_SOCKET = 0xFFFFFFFF;  // = ~0
  dword gSocket = 0xFFFFFFFF;  // = INVALID_SOCKET
}

// Multicast RX: open a UDP socket, then join the group.
void joinMc()
{
  gSocket = UdpOpen( 0, 40001 );
  if (gSocket != INVALID_SOCKET)
    IpJoinMulticastGroup( gSocket, 1, IpGetAddressAsNumber("239.0.0.123") );
}
```

Leave with `IpLeaveMulticastGroup(socket, ifIndex, addr)`.

`IpSetSocketOption` sets one option; the string-name form is the readable one (Source: `IpSetSocketOption`):

```text
long IpSetSocketOption(dword socket, char level[], char name[], long value);  // returns 0 on success
```

Common options (`level`, `name`, `value`): `"SOL_SOCKET","SO_BROADCAST",1` (allow UDP broadcast sends), `"SOL_SOCKET","SO_KEEPALIVE",1` (TCP keep-alive), `"IPPROTO_TCP","TCP_NODELAY",1` (disable Nagle).

```capl
// requires: Ethernet/TCP-IP CANoe context (does not compile in standalone CANalyzer profile)
// Enable broadcast on a UDP socket before sending to a broadcast address.
void enableBroadcast(dword socket)
{
  if (IpSetSocketOption(socket, "SOL_SOCKET", "SO_BROADCAST", 1) != 0)
    write("SO_BROADCAST failed, err=%d", IpGetLastSocketError(socket));
}
```

## Anti-patterns (quick reference)

- Building a new `ethernetPacket` when you only need to forward -> use `output(this)`.
- `<proto>.Init()` without `pkt.CompletePacket()` before `output()` -> malformed frame.
- Reading `this.<proto>.<field>` without `this.<proto>.IsAvailable()` -> runtime error stops the measurement.
- Referencing `INVALID_SOCKET` / `SOCKET_ERROR` / `WSA_INVALID_PARAMETER` without defining them as `const` in `variables {}` -> undefined-symbol compile error.
- Initializing a global socket handle with `= INVALID_SOCKET` (a const) -> use the literal `0xFFFFFFFF`.
- Treating socket calls as blocking and reading the buffer right after `Tcp/UdpReceive...` -> data arrives in the `On*` callback; re-arm receive inside it, and check `IpGetLastSocketError != WSA_IO_PENDING` (or `!= WSAEWOULDBLOCK` for connect).
- Discarding the `UdpSendTo`/`TcpSend` return -> a `0` is synchronous success with **no** `OnUdpSendTo`/`OnTcpSend` callback; put post-send logic where both the sync and async paths reach it.
- Calling `GetSource/DestinationIPEndpoint` after guarding IP only -> also guard a transport layer (`udp`/`tcp`) and check the return (`-1` no IP, `-2` no transport) before printing.

## Cross-references

- `UdpSocket` / `TcpSocket` / `IP_Address` / `IP_Endpoint` data types and their method-style API: see data-types-reference.md.
- Byte buffers, `elcount`, and string/byte conversions for payloads: see strings-and-arrays.md.

## Common Mistakes

### `Init()` without `CompletePacket()` before `output()`

```capl
// WRONG — CompletePacket() not called; headers and checksums unfinished
ethernetPacket pkt;
pkt.ipv4.Init();
pkt.udp.Init();
output(pkt);   // malformed packet on the wire
```

```capl
// RIGHT
ethernetPacket pkt;
pkt.ipv4.Init();
pkt.udp.Init();
pkt.CompletePacket();   // finalize headers and checksums
output(pkt);
```

If you called `pkt.ipv4.Init()` (or `pkt.udp.Init()`, etc.), always call `pkt.CompletePacket()` before `output(pkt)`; otherwise headers and checksums are not finalized and the packet on the wire is malformed.

### Ignoring return values of `GetSourceIPAddress` / `GetDestinationIPAddress`

```capl
// WRONG — return value ignored; addressSrc may be uninitialized on failure
ip_Address addressSrc;
this.GetSourceIPAddress(addressSrc);
write("src: %s", addressSrc);
```

```capl
// RIGHT
ip_Address addressSrc;
long result;
result = this.GetSourceIPAddress(addressSrc);
if (result != 0)
{
  write("Failed to read source IP address (err=%d)", result);
  return;
}
write("src: %s", addressSrc);
```

Many `ethernetPacket` getter functions write their result into an output parameter and return a status code. Always check the return value before using the output parameter; on failure the parameter contents are undefined.

### Using Winsock constant names without defining them

```capl
// WRONG — INVALID_SOCKET is not a predefined CAPL constant
dword sock;
sock = TcpOpen(...);
if (sock == INVALID_SOCKET) { ... }   // compile error or undefined symbol
```

```capl
// RIGHT — define the constants in variables {} first
variables
{
  const dword INVALID_SOCKET        = 0xFFFFFFFF;
  const long  SOCKET_ERROR          = -1;
  const long  WSA_INVALID_PARAMETER = 87;
}

dword sock;
sock = TcpOpen(...);
if (sock == INVALID_SOCKET) { ... }
```

`INVALID_SOCKET`, `SOCKET_ERROR`, and `WSA_INVALID_PARAMETER` are Winsock names that CAPL does not predefine. Declare them as `const` in `variables {}` before use.
