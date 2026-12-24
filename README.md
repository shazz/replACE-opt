# replACE-opt

A lighter replACE 0.37, the replayer of **ACE Tracker** for the Atari Falcon030: in most songs about **a quarter of the 68030 time** of the original, with
the same sound to the bit. Use it in your demos and games.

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
python3 replopt.py REPLACE.BIN        # writes REPLOPT.BIN (34,251 bytes) next to it
```

Then put `REPLOPT.BIN` where your program includes or loads `REPLACE.BIN`. Nothing else changes: the same entry, the same functions
(`REPLACE.DEF` of the original package stays valid), the same `.AM` modules. **Songs need no conversion.**

The tool checks your file before and the result after: another version is refused, and what comes out is exactly the file that was measured here.

### Two versions

| | command | sound goes | 68030 for *Easy* |
|---|---|---|---|
| **fast** (default) | `replopt.py REPLACE.BIN` | from the DSP straight to the DAC (SSI, through the sound matrix) | 9.6 % |
| **careful** | `replopt.py REPLACE.BIN --host-port` | through the DMA buffer, as in 0.37 | 24.5 % |

Take the careful one if your program draws an **oscilloscope from the DMA buffer** (the fast one leaves no output there), uses the sound matrix itself, or if
the fast one gives trouble on your machine. The fast one falls back to the careful way by itself when the SSI has no clock.

## What it gains

What the main program loses to the music, in % of a 16 MHz 68030, measured with an idle loop.

FPGA Falcon, 60 seconds each:

| song | replACE 0.37 | `--host-port` | **fast** |
|---|---|---|---|
| *Easy* (Nemo) | 45.6 | 24.5 | **9.6** |
| *400 Beats* | 47.6 | 27.8 | **13.3** |

Hatari (a version that runs the DSP at the real 32 MHz), 200 seconds for the first two and 90 for the others:

| song | replACE 0.37 | `--host-port` | **fast** |
|---|---|---|---|
| *Easy* | 43.8 | 24.0 | **11.0** |
| *400 Beats* | 47.8 | 26.7 | **14.1** |
| Dspchip (505) | 43.4 | 24.5 | **11.5** |
| Inquire (505) | 55.9 | 27.9 | **15.2** |
| Saturate (505) | 56.4 | 32.2 | **19.3** |
| Wawing (505) | 48.1 | 24.7 | **11.5** |
| Fx_sux (AIO) | 45.9 | 26.1 | **13.0** |
| Timeapar (AIO) | 48.0 | 25.3 | **12.4** |
| Nailvarn (Damo) | 63.4 | 40.0 | **27.3** |
| 0_00 (Frequent) | 41.9 | 23.6 | **10.9** |
| Spaceneb (TimC) | 42.3 | 23.9 | **10.6** |

The peaks fall less than the mean: a block in which many notes start still costs 50 to 63 % of its 3.9 ms (0.37: 56 to 72 %, both songs on the FPGA Falcon);
with `--host-port` such a block can even cost a little more than in 0.37. The fullest blocks of Saturate and Nailvarn leave the DSP almost no reserve; they
played through without a late block.

**It has not been run on an original Falcon030 yet.** The fast version's way through the SSI is proven in Hatari and on an FPGA Falcon only. If you try it on a
real one, please open an issue and tell how it went.

## Is it really the same sound?

Yes, compared word by word with 0.37 (a block is 128 samples, 3.9 ms):

- **fast**, recorded at the DAC in Hatari: 59,000 blocks of *Easy*, 49,000 of *400 Beats* (the whole songs), 23,000 of each of the nine others: identical
- **careful**, in Hatari: 60,000, 50,000 and 24,000 blocks of the same songs: identical
- **fast**, on the FPGA Falcon: 5,996 blocks of *Easy* and of *400 Beats*, what the DSP sends to the DAC: identical
- nine modules with random instruments, effects and notes: identical over 4,000 to 5,000 blocks each

## What was done

- **The voices live in the DSP now:** envelopes, LFOs, modulation and sample stepping. The 68030 only sends notes, changes and filter coefficients.
- **The DSP plays by itself:** its SSI feeds the DAC, and the DMA plays the echo ring to the DSP. Of 640 words a block over the host port, 128 are left (fast version).
- Row work overlaps the synthesis: notes reach the DSP by its host interrupt, instruments are loaded one row ahead.
- On a 68030 clearly faster than 16 MHz, transfers ask the DSP before each word: at 32 MHz the original overtakes the DSP in Hatari and switches itself off, this
  one plays. Not tried on a real accelerated Falcon.

## Differences a program could notice

- The DMA buffer does not hold the output (fast version only, see above).
- While playing, the sound matrix is set to `$1191`/`$219B`; EXIT restores it (fast version only).
- CLEAR_ECHO acts up to 4 blocks later (`--host-port`: 1).
- A second module with another echo length clears the echo.
- DELAY_DISABLE works; in 0.37 it ends the music.
- Two mistakes in a module sound different, because 0.37 plays whatever lies in memory there: sample notes above the pitch table, and a note without instrument on a
  fresh voice.

## Known bugs of 0.37, kept on purpose

- **Filter, in songs with sample voices.** If the last playing voice is a sample voice, part of the filter's modulation is read from a wrong table.
  Repaired, the sound differs a little from 0.37's (*400 Beats*: at most 456 of 32,768 in the blocks that differ; *Easy*: no difference). If you want it repaired:
  `python3 replopt.py REPLACE.BIN --filter-fix` (the fast version with the repair; it was tested less than the other two)
- `GET_NUMBER_OF_VOICES` only looks at the first voice and answers 16 or 0.

## Tests

```sh
python3 -m unittest discover -s tests       # REPLACE_BIN=/path/to/REPLACE.BIN also makes and checks the real files
```

## Licence

The tool, the patches' new bytes and the texts: MIT, see [LICENSE](LICENSE). This licence does **not** cover replACE itself or the file that the tool
makes from it: that remains Thomas Bergström's work, and his terms apply. Credit him, ACE Tracker and New Beat in what you release.
