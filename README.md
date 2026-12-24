# replACE-opt

A lighter replACE 0.37, the replayer of **ACE Tracker** for the Atari Falcon030: about **a fifth less of the 68030**, the same sound to the bit,
and a drop-in for the original file. Use it in your demos and games.

**ACE Tracker and replACE are by Thomas Bergström (New Beat).** This repository contains none of his code or data and no songs: only a small tool
that makes the faster replayer from *your own* copy of `REPLACE.BIN`. You find both on
[New Beat's productions page](https://newbeat.atari.org/main.php?page=productions). This project is not affiliated with New Beat.

## Use

You need Python 3.9 or later and the original replACE **0.37**:

1. Open [New Beat's productions page](https://newbeat.atari.org/main.php?page=productions), go to **"Replace v0.37"** and download `REPLV037.ZIP`
   (the download button is a form: there is no direct link).
2. Unpack it. You need `REPLACE.BIN` (60,598 bytes).
3. Patch it:

```sh
python3 replopt.py REPLACE.BIN        # writes REPLOPT.BIN (59,327 bytes) next to it
```

Then put `REPLOPT.BIN` where your program includes or loads `REPLACE.BIN`. Nothing else changes: the same entry, the same functions
(`REPLACE.DEF` of the original package stays valid), the same `.AM` modules. **Songs need no conversion.**

The tool checks your file before and the result after: another version is refused, and what comes out is exactly the file that was measured here.

## What it gains

What the main program loses to the music, on a 16 MHz Falcon030, measured with an idle loop over whole songs in Hatari (cycle-exact 68030, DSP emulated)
and over 60 seconds on an FPGA Falcon:

| song | replACE 0.37 | replACE-opt | less |
|---|---|---|---|
| *Easy* (Nemo), Hatari, 201 s | 43.3 % | **33.3 %** | 23 % |
| *400 Beats*, Hatari, 190 s | 46.9 % | **36.4 %** | 22 % |
| *Easy*, FPGA Falcon, 60 s | 45.0 % | **35.7 %** | 21 % |
| *400 Beats*, FPGA Falcon, 60 s | 47.4 % | **38.1 %** | 20 % |

The worst block of a song matters too, because replACE stops the music when one takes longer than a block's 3.9 ms (the replayer's own CPU load, FPGA
Falcon): *Easy* 56 → 44 %, *400 Beats* 72 → 63 %.

It has not been run on an original Falcon030 yet. If you try it on one, please open an issue and tell how it went.

## Is it really the same sound?

Yes, compared sample by sample in Hatari: 60,000 blocks of *Easy* (234 seconds: the whole song and into its repeat) and 50,000 of *400 Beats* are identical to
those of 0.37 (the filter table computed by the FPU was compared over a shorter stretch). One change came after those recordings, in `GET_CPU_LOAD` alone; 9,000 blocks
of each song were compared again. On the FPGA Falcon the checksums over 6,000 blocks of both songs are equal.

## What was done

The DSP program is untouched. In the 68030's interrupt (256 times a second):

- one pass over the voices for sample positions and envelopes and one for LFO and modulation, where there were four; the second only visits voices that play
- silent voices, absent sample voices and slides that do not run are skipped at once
- shorter addressing, and values that go straight from the table to the DSP's host port
- on a 68030 that is clearly faster than 16 MHz, transfers that ask the DSP before each word: at 32 MHz the original overtakes the DSP in Hatari and
  switches itself off, this one plays. Not tried on a real accelerated Falcon.
- `GET_CPU_LOAD` without the jumps it had when the DMA changed its buffer

What stays: 640 words a block over the host port. That is the wall, and why it is "a fifth" and not more.

## Known bugs of 0.37, kept on purpose

- **Filter, in songs with sample voices.** If the last playing voice is a sample voice, part of the filter's modulation is read from a wrong table.
  Repaired, the sound differs a little from 0.37's (*400 Beats*: at most 456 of 32,768 in the blocks that differ; *Easy*: no difference). If you want it repaired:
  `python3 replopt.py REPLACE.BIN --filter-fix`
- `GET_NUMBER_OF_VOICES` only looks at the first voice and answers 16 or 0.

## Tests

```sh
python3 -m unittest discover -s tests       # REPLACE_BIN=/path/to/REPLACE.BIN also makes and checks the real files
```

## Licence

The tool, the patches' new bytes and the texts: MIT, see [LICENSE](LICENSE). This licence does **not** cover replACE itself or the file that the tool
makes from it: that remains Thomas Bergström's work, and his terms apply. Credit him, ACE Tracker and New Beat in what you release.
