# Memory banks {#memory-banks}

The 8502 still sees 64 KB at a time. The **MMU** (memory management unit, chip 8722) decides what fills those 64 KB: RAM bank 0 or 1, the ROMs, the I/O chips. It replaces the three banking bits of the C64's processor port.

## Map of the C128 mode {#c128-memory-map}

| Addresses | Usual contents |
|---|---|
| $0000-$03FF | Zero page, stack, system variables: RAM shared by both banks |
| $0400-$07E7 | 40-column screen of the VIC-II |
| $0A00-$1BFF | More system variables, buffers, sprite shapes, function key texts |
| $1C00-$3FFF | Bitmap screen of BASIC 7.0 when [GRAPHIC](#graphic) reserves it; else program text |
| $1C01 | Start of a BASIC 7.0 program (in bank 0) |
| $4000-$7FFF | BASIC ROM, low part |
| $8000-$BFFF | BASIC ROM, high part, with the machine language monitor |
| $C000-$CFFF | Screen editor ROM |
| $D000-$DFFF | I/O: VIC-IIe $D000, SID $D400, MMU $D500, VDC $D600, colour RAM $D800, CIA 1 $DC00, CIA 2 $DD00 |
| $E000-$FFFF | KERNAL ROM |
| $FF00-$FF04 | MMU registers, visible in every configuration |

A BASIC program lives in bank 0, from $1C01 up to $FEFF; its variables, arrays and strings live in bank 1, from $0400 to $FEFF. That is where the 122365 free bytes come from.

Under every ROM there is RAM. A configuration of the MMU says, area by area, whether the CPU sees the ROM, the I/O or the RAM, and which RAM bank.

## The MMU registers {#mmu}

The MMU has eleven registers at $D500-$D50A, in the I/O area, and a copy of some of them at $FF00-$FF04, which stays visible even when the I/O area is switched off.

| Address | Name | Role |
|---|---|---|
| $D500 / $FF00 | CR | Configuration register: what the CPU sees now |
| $D501-$D504 | PCR A-D | Four prepared configurations |
| $FF01-$FF04 | LCR A-D | Writing any value here copies PCR A-D into CR |
| $D505 | MCR | Mode: 8502 or Z80, C64 or C128 mode, cartridge lines, 40/80 key |
| $D506 | RCR | Shared RAM and VIC-II RAM bank |
| $D507-$D508 | P0L, P0H | Where the zero page is |
| $D509-$D50A | P1L, P1H | Where the stack page is |
| $D50B | VR | Version: $20 on a C128 (two 64 KB banks) |

### Configuration register {#mmu-cr}

| Bits | Area | Values |
|---|---|---|
| 0 | $D000-$DFFF | 0: I/O; 1: ROM or RAM as the bits 4-5 say |
| 1 | $4000-$7FFF | 0: BASIC ROM low; 1: RAM |
| 2-3 | $8000-$BFFF | 00: BASIC ROM high; 01: internal function ROM; 10: external function ROM; 11: RAM |
| 4-5 | $C000-$FFFF | 00: KERNAL and editor ROM; 01: internal function ROM; 10: external function ROM; 11: RAM |
| 6 | everything | RAM bank 0 or 1 |
| 7 | | Unused on a 128 KB machine |

So $00 gives every ROM, the I/O and RAM bank 0 (BASIC's "bank 15"), $3F gives RAM bank 0 alone and $7F RAM bank 1 alone.

```asm
    lda #$3f
    sta $ff00      // all RAM, bank 0: $FF00 is still there
    ...
    lda #$00
    sta $ff00      // back to ROMs and I/O
```

Programs prepare their configurations in PCR A-D once, then switch with a single write to an LCR address: `sta $ff01` puts PCR A into CR whatever the value written.

### Shared RAM {#shared-ram}

RCR ($D506) makes part of the RAM the same in both banks, so that code and data there are seen whatever bank is chosen:

| Bits | Role |
|---|---|
| 0-1 | Size of the shared area: 1, 4, 8 or 16 KB |
| 2 | Shared at the bottom of memory ($0000 up) |
| 3 | Shared at the top of memory (up to $FFFF) |
| 6 | RAM bank seen by the VIC-II |

The KERNAL shares the first 1 KB ($0000-$03FF). Reads and writes there always go to bank 0.

### Zero page and stack {#page-pointers}

P0H/P0L and P1H/P1L move the zero page and the stack page to any page of any bank. The high byte (bank) must be written first; the move happens when the low byte is written. The page that takes their place at $0000 or $0100 sees the original page 0 or 1.

## The 8502 port {#processor-port}

The port at $00/$01 keeps its cassette bits (3 to 5), but its bits 0 to 2 no longer choose the banking. In C128 mode:

| Bit | Role |
|---|---|
| 0 | Colour RAM bank seen by the CPU at $D800 |
| 1 | Colour RAM bank seen by the VIC-II |
| 2 | Whether the VIC-II reads the character ROM or RAM |
| 6 | Input: CAPS LOCK key, 0 while it is down |

The colour RAM has two banks of 1 KB, so that the 40-column text screen and a bitmap screen can each keep their colours.
