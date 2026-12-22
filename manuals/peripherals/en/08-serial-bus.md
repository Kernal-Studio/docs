# The serial bus {#serial-bus}

Disk drives and printers connect to the C64 through the serial bus, a serial version of the IEEE-488 bus of the older Commodore PET. Devices are chained: each one has two sockets, and all of them share the same lines. Every device has a number: 4 and 5 for printers, 8 to 11 for drives as a rule. The C64 is always the controller: it decides who talks and who listens.

## The connector {#serial-connector}

| Pin | Signal | Use |
|---|---|---|
| 1 | SRQ | Service request; read on the FLAG pin of CIA 1, not used by the C64's KERNAL (the C128 uses it as a fast clock) |
| 2 | GND | Ground |
| 3 | ATN | Attention: driven by the C64 only, low while it sends commands |
| 4 | CLK | Clock, driven by the talker |
| 5 | DATA | Data, and the listener's acknowledgements |
| 6 | RESET | Reset of the devices, tied to the C64's reset |

All signals are active low and open collector: each device can only pull a line low or release it, and a line is high (about 5 V) only when every device releases it. A line pulled low by anyone is "true". Two devices can thus drive the same line without harm, and a device can hold a line to say "wait".

## The lines on CIA 2 {#serial-cia2}

The C64 drives and reads the lines through port A of CIA 2 (`$DD00`, [CI2PRA](c64-memory#ci2pra)). Output bits go through inverters: writing 1 pulls the line low. Input bits read the line itself: 0 means low.

| Bit of `$DD00` | Direction | Line |
|---|---|---|
| 3 | Out | ATN (1 = pulled low) |
| 4 | Out | CLK (1 = pulled low) |
| 5 | Out | DATA (1 = pulled low) |
| 6 | In | CLK (0 = low) |
| 7 | In | DATA (0 = low) |

Bits 0-1 of the same register choose the VIC-II bank and bit 2 is a user port line: a program must keep them when it writes the bus bits. See [CIA 2 port A](cia#serial-bus).

## Sending a byte {#serial-handshake}

One device talks, one or more listen. A byte goes bit by bit, least significant first, with the talker driving CLK and DATA, and the listeners acknowledging on DATA.

- 1\. **Talker ready.** Between bytes, the talker holds CLK low and the listeners hold DATA low. When the talker has a byte, it releases CLK.
- 2\. **Listeners ready.** Each listener releases DATA when it can take a byte; DATA goes high when the slowest one is ready. There is no time limit here.
- 3\. **Bits.** The talker pulls CLK low again, then for each of the 8 bits: it sets DATA (released for 1, pulled low for 0), releases CLK to say the bit is valid, holds it for a few tens of microseconds, then pulls CLK low and releases DATA. Listeners read DATA while CLK is high.
- 4\. **Acknowledge.** After the eighth bit, the talker keeps CLK low; a listener must pull DATA low within 1 ms to say it took the byte. Without it, the talker reports an error.

The KERNAL's routines move a few hundred bytes per second this way; fast loaders reach many times more by running their own protocol on both sides (two bits at a time on CLK and DATA, no handshake for each bit, timing counted in cycles).

## End or identify (EOI) {#serial-eoi}

The last byte of a transfer is marked by a delay. At step 2, once DATA is high, the talker waits instead of starting the bits. If CLK has not gone low after about 200 µs, the listener knows the next byte is the last one: it pulls DATA low for at least 60 µs, then releases it, as an acknowledgement. The talker then sends the byte as usual.

The KERNAL sets bit 6 of [STATUS](kernal#status) (`$90`) after receiving a byte marked this way: a program reading a file stops when it sees it.

## Commands {#serial-commands}

While ATN is low, every device listens and the bytes sent by the C64 are commands. When the C64 pulls ATN, each device must pull DATA low within 1 ms; if DATA stays high, nobody is there, and the KERNAL sets bit 7 of STATUS: "device not present".

| Byte | Command | Meaning |
|---|---|---|
| `$20` + device | LISTEN | The device (0 to 30) will receive the next data |
| `$3F` | UNLISTEN | All listeners stop listening |
| `$40` + device | TALK | The device will send data |
| `$5F` | UNTALK | The talker stops |
| `$60` + channel | Secondary address (DATA) | After LISTEN or TALK: the channel (0 to 15) to use |
| `$E0` + channel | CLOSE | After LISTEN: closes the channel |
| `$F0` + channel | OPEN | After LISTEN: opens the channel; the file name follows as data |

Device 31 does not exist: its LISTEN and TALK values are UNLISTEN and UNTALK. The KERNAL routines [LISTEN](kernal#listen), [SECOND](kernal#second), [TALK](kernal#talk), [TKSA](kernal#tksa), [UNLSN](kernal#unlsn) and [UNTLK](kernal#untlk) send them; [CIOUT](kernal#ciout) and [ACPTR](kernal#acptr) send and receive data bytes.

After TALK and its secondary address, the roles turn round: the C64 releases ATN and CLK and holds DATA, and the device takes over CLK as the talker.

#### A LOAD on the bus

`LOAD"GAME",8` gives this exchange:

| Step | Under ATN | Data |
|---|---|---|
| Open the file | LISTEN 8 (`$28`), OPEN 0 (`$F0`) | "GAME", last byte with EOI |
| | UNLISTEN (`$3F`) | |
| Read it | TALK 8 (`$48`), channel 0 (`$60`) | The drive sends the load address and the program, last byte with EOI |
| | UNTALK (`$5F`) | |
| Close it | LISTEN 8 (`$28`), CLOSE 0 (`$E0`) | |
| | UNLISTEN (`$3F`) | |

Secondary addresses 0 and 1 are the drive's channels for LOAD and SAVE; 2 to 14 are free for data files; 15 is the [command channel](#dos-commands).
