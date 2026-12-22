# Overview {#overview}

The 6510 processor of the Commodore 64 addresses 64 KB, from `$0000` to `$FFFF`. The machine has 64 KB of RAM, which fills the whole address space, plus three ROMs (BASIC, KERNAL and the character generator) and the I/O chips. ROMs and I/O are placed *over* parts of the RAM: what the processor actually sees at an address depends on the banking, controlled by the processor port at `$01` (see [Banking](#banking)).

Writes always reach the RAM, even where a ROM is visible: a program can fill the RAM hidden under the BASIC or KERNAL ROM without switching anything, but must hide the ROM to read it back. The I/O area is the exception: when the I/O is visible, writes go to the chips, not to the RAM below.

The video chip (VIC-II) has its own view of memory: it sees 16 KB at a time and always reads RAM, except for the character ROM which it finds in two of its four banks (see [VIC-II banks](#vic-banks)).

## The address space {#address-space}

The table shows the default layout, as seen just after power-on (processor port `$37`, no cartridge).

| Addresses | Size | Default content |
|---|---|---|
| `$0000-$00FF` | 256 bytes | Zero page: processor port, BASIC and KERNAL variables |
| `$0100-$01FF` | 256 bytes | Processor stack |
| `$0200-$03FF` | 512 bytes | System area: input buffer, tables, RAM vectors, cassette buffer |
| `$0400-$07FF` | 1 KB | Text screen (1000 bytes) and sprite pointers |
| `$0800-$9FFF` | 38 KB | BASIC program, variables and strings |
| `$A000-$BFFF` | 8 KB | BASIC ROM (RAM underneath) |
| `$C000-$CFFF` | 4 KB | Free RAM, never covered by a ROM |
| `$D000-$DFFF` | 4 KB | I/O chips and color RAM, or character ROM, or RAM |
| `$E000-$FFFF` | 8 KB | KERNAL ROM (RAM underneath) |

## Zero page and system area {#system-area}

The first page (`$0000-$00FF`) is the **zero page**: the 6510 reaches it with shorter and faster instructions, and only there can it use indirect addressing through a pointer `($nn),Y`. BASIC and the KERNAL use almost all of it. The bytes `$FB-$FE` are left unused by the system and are the usual place for the pointers of a machine language program; many more become available when BASIC is not used.

Page 1 (`$0100-$01FF`) is the hardware stack: `JSR`, `PHA` and interrupts push there, from `$01FF` downwards. Its bottom part doubles as work space, since the stack seldom grows that deep: BASIC turns numbers into text at `$00FF-$010A`, and the tape routines log read errors at `$0100-$013E`.

Pages 2 and 3 hold the BASIC input buffer, the tables of open files, the keyboard buffer, editor variables, and from `$0300` a table of **RAM vectors**. The KERNAL and BASIC jump through these vectors for interrupts and for the main I/O routines, so a program can redirect them, for example the IRQ vector `$0314-$0315`. The KERNAL routine `RESTOR` (`$FF8A`) puts back the default values.

## Free memory {#free-memory}

Besides the 4 KB at `$C000-$CFFF`, a few places of the low memory are never touched by BASIC or the KERNAL:

| Addresses | Size | Note |
|---|---|---|
| `$0002` | 1 byte | Unused zero page byte |
| `$FB-$FE` | 4 bytes | Free zero page bytes, for two pointers |
| `$02A7-$02FF` | 89 bytes | Unused system bytes |
| `$0313` | 1 byte | Unused byte between the USR vector and the IRQ vector |
| `$0334-$033B` | 8 bytes | Unused bytes after the RAM vectors |
| `$033C-$03FB` | 192 bytes | Cassette buffer: free as long as no tape operation runs |
| `$03FC-$03FF` | 4 bytes | Unused bytes after the cassette buffer |
| `$07E8-$07F7` | 16 bytes | Between the default screen and the sprite pointers |

A program that does not return to BASIC can also use most of the BASIC work bytes of the zero page (`$03-$8F`); the KERNAL bytes (`$90-$FA`) stay in use as long as its interrupt handler or I/O routines run. Opening an RS-232 file takes 512 bytes from the top of BASIC memory for its buffers.

## BASIC memory {#basic-memory}

A BASIC program starts at `$0801` (the byte at `$0800` must be zero). After the program text come the simple variables, then the arrays; strings are stored from the top of BASIC memory (`$9FFF`) downwards. Pointers in the zero page describe this layout:

| Pointer | Address | Points to |
|---|---|---|
| `TXTTAB` | `$2B-$2C` | Start of the program text |
| `VARTAB` | `$2D-$2E` | Start of the simple variables (end of program) |
| `ARYTAB` | `$2F-$30` | Start of the arrays |
| `STREND` | `$31-$32` | End of the arrays, first free byte |
| `FRETOP` | `$33-$34` | Bottom of the string area |
| `MEMSIZ` | `$37-$38` | Top of BASIC memory, plus one (`$A000`) |

Lowering `MEMSIZ` (followed by `CLR`) protects the RAM above it from BASIC, a common way to reserve room for machine code or graphics.
