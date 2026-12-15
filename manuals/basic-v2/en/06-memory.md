# Memory and machine language {#memory}

BASIC V2 has no statement for graphics, sound or sprites: everything beyond text is done by reading and writing memory and the chip registers directly, or by calling machine-language routines.

## PEEK and POKE {#peek-and-poke}

[PEEK](#peek) returns the byte (0 to 255) stored at an address from 0 to 65535; [POKE](#poke) writes one:

```basic
10 POKE 53280,0:POKE 53281,0
20 PRINT PEEK(53280) AND 15
```

Line 10 makes the border and the background black (VIC-II registers at 53280 and 53281). The colour registers only keep 4 bits, so the other bits read back as anything: masking with `AND 15` gives the colour.

Some useful addresses: 1024–2023 for the screen memory, 55296–56295 for the colour memory, 53248 for the VIC-II, 54272 for the SID, 56320 for the first CIA (keyboard and joysticks). At addresses covered by the BASIC and Kernal ROMs (40960–49151 and 57344–65535), PEEK returns the ROM contents, whereas POKE writes into the RAM underneath.

## BASIC memory layout {#memory-layout}

By default the program starts at 2049 ($0801) and BASIC may use memory up to 40959 ($9FFF). Inside that area, BASIC keeps pointers in page zero, each one two bytes, low byte first:

| Addresses | Points to |
|---|---|
| 43–44 | start of the program text (2049) |
| 45–46 | start of the simple variables, right after the program |
| 47–48 | start of the arrays |
| 49–50 | end of the arrays |
| 51–52 | bottom of the string storage (strings grow downward) |
| 53–54 | last string used (internal) |
| 55–56 | top of memory used by BASIC (40960) |

The memory between the end of the arrays and the bottom of the strings is the free space reported by [FRE](#fre). A pointer is read with `PEEK(43)+256*PEEK(44)`.

To protect an area for machine code or graphics at the top of BASIC memory, lower the top pointer and clear the variables, for example to reserve 8 KB from 32768:

```basic
POKE 55,0:POKE 56,128:CLR
```

The area from 49152 to 53247 ($C000–$CFFF) is never used by BASIC and is the classic place for machine-language routines.

## Calling machine code {#machine-code}

[SYS](#sys) runs a machine-language routine at a given address; the routine ends with `RTS` to return to BASIC. Before the call, the processor registers A, X, Y and P are loaded from 780, 781, 782 and 783, and they are stored back there afterwards, which gives a simple way to pass values:

```basic
10 POKE 781,10:POKE 782,5:POKE 783,0
20 SYS 65520
```

This example calls the Kernal PLOT routine to place the cursor on row 10, column 5 (carry clear means *set the position*).

[USR](#usr) is a function: it puts its argument in the floating-point accumulator and jumps to the address stored in 785–786; the routine leaves its result in the same accumulator. It is rarely used because converting values requires calling BASIC's internal routines.

## Waiting for hardware {#waiting-for-hardware}

[WAIT](#wait) pauses the program until a bit pattern appears at an address. `WAIT A,M` waits until `PEEK(A) AND M` is non-zero; `WAIT A,M,X` first inverts the bits of X, so it waits until `(PEEK(A) XOR X) AND M` is non-zero.

```basic
WAIT 198,255
```

waits until a key is in the keyboard buffer (its counter is at 198). Since only RUN/STOP + RESTORE can interrupt a WAIT that never ends, it must be used carefully.

[FRE](#fre) returns the free memory; when more than 32767 bytes are free the result is negative and must be corrected with `FRE(0)+65536`. Calling FRE also forces a collection of unused strings.
