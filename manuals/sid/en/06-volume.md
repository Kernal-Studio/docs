# Volume and samples {#volume}

The low 4 bits of `$D418` set the master volume of the chip, from 0 (silent) to 15 (full). The same register holds the [filter modes](#filter-modes) and 3OFF in its upper bits, so every write must carry both halves:

```text
lda filtermode     // copy of the upper bits, kept in RAM
ora #$0f           // volume 15
sta $d418
```

## Master volume {#master-volume}

The volume scales everything: the three voices, direct or filtered, and the external input. Nothing sounds while it is 0, which is its value after a reset; a program that plays sound must set it first. The KERNAL writes 0 into `$D418` at every reset and on RUN/STOP + RESTORE (routine `IOINIT`), and touches no other SID register: frequencies, envelopes and control registers keep whatever was there, which is why the [recipes](#recipes) clear all 25 registers before playing. Players usually set it to 15 and shape the loudness with the envelopes; fading a whole tune out is done by lowering it step by step.

On the 6581 especially, the volume also scales a constant offset of the chip (see below): changing it moves the output level even when the voices are silent.

## Playing samples through the volume {#digis}

On the 6581, the output of the chip carries a constant offset: even with every voice silent, changing the volume changes the output level, and each write to `$D418` makes a small click. Writing the volume quickly with successive values of a recorded sound plays it back: this is the classic way to play **digitised samples** ("digis") on a C64, with 4 bits of resolution.

How it is done:

- the samples are stored as 4-bit values, often two per byte;
- a timer interrupt, often an NMI from a CIA 2 timer, fires at the playback rate (typically a few kHz) and writes the next sample into the low bits of `$D418`, keeping the filter bits in the upper bits;
- the music on the three voices can go on at the same time.

Each sample costs an interrupt, so playback at a high rate takes a large part of the processor time, and the VIC-II's bad lines and sprites make the timing uneven unless the program accounts for them.

On the **8580** the offset is very small and this technique is nearly inaudible. Programs that must play samples on both models use other techniques, beyond the scope of this manual.

For the same reason, a 6581 clicks when a program first sets the volume, at the start of a tune.
