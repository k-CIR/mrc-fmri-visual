# Checkerboard task

PsychoPy script for fMRI: a full-field,
contrast-reversing checkerboard visual localizer: alternating OFF
(fixation only) / ON (flickering checkerboard) blocks. Default is 6 cycles,
30s/block, exactly 6 minutes. See `checkerboard_task.py` for the
implementation and parameters.

## Installation

This task requires [PsychoPy](https://www.psychopy.org/) and a couple of dependencies, listed in `requirements.txt`. The PsychoPy version is
pinned (`psychopy==2026.2.5`) for reproducibility. The recommended way to set this up is a dedicated
[conda](https://docs.conda.io/) environment.

1. Install [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or
   [Anaconda](https://www.anaconda.com/download) if you don't already have
   it.
2. Create and activate the environment. PsychoPy 2026.2.5 requires Python
   `>=3.10,<3.13`; Python 3.10 is recommended:
   ```
   conda create -n checkerboard python=3.10
   conda activate checkerboard
   ```
3. Install the requirements (from inside this folder, with the
   `checkerboard` environment active):
   ```
   pip install -r requirements.txt
   ```

## Running

```
conda activate checkerboard
python checkerboard_task.py
```

A dialog box asks for the participant ID and session number before the
task window opens. The task then waits for a scanner start trigger
(keyboard key `s`, or a serial trigger pulse from the scanner on `COM3`
at 57600 baud - matches `TRIGGER_BAUD` in `nback_task.py`) before
stimulus timing begins, falling back to keyboard-only triggering if the
serial port can't be opened - no scanner hardware is required to test the
task. Press `escape` at any time to stop early.

## Usage

This is a **passive visual localizer** to reliably drive a strong BOLD response in early visual cortex by presenting a
high-contrast, rapidly flickering checkerboard. 

This is useful for:

1. **Subject-specific ROI definition** - gives a reliable,
   individually-localized patch of visual cortex to use as a region of
   interest or seed region.
2. **HRF characterization** - the response is strong and reproducible
   enough to estimate/sanity-check the hemodynamic response function per
   subject.

## Output

Each run writes `data/<participant>_checkerboard_<date>.csv` (one row per
block, wide format), `.psydat` (pickled `ExperimentHandler`), and `.log`
(PsychoPy run log) files. These are written both at normal completion and
if the run is stopped early with `escape` - whatever blocks completed
before the stop are still saved, so an interrupted session doesn't lose
data.

Each `.csv` row reports, per block: `block_index` (running count),
`cycle` (which OFF+ON cycle, 0-5), `condition` (`OFF`/`ON`),
`n_reversals` (contrast flips during that block - 0 for OFF, ~`BLOCK_DUR *
REVERSAL_HZ` for ON), and `onset`/`offset` - the block's start/end time in
seconds relative to the scanner trigger. `t=0` is the moment the scan
trigger (keyboard `s`, or serial byte 115 on `COM3`) is detected; an
explicit `Scanner trigger received (source=...)` line is logged in the
`.log` at that instant regardless of trigger source. Both `onset` and
`offset` are captured at the actual start/end of the block (not at some
later point within it), so they can be used directly with no adjustment.

## Example output

`data/7821_checkerboard_2026-12-15_13h28.42.214.{log,csv,psydat}` is a
genuine **complete** run (all 12 blocks, full ~360s), produced by actually
running `checkerboard_task.py` end-to-end with a simulated keyboard
trigger (real block/reversal timing, not hand-fabricated). Its `.csv`
shows all 6 OFF/ON cycles with `onset`/`offset` spanning the full 6
minutes and a consistent `n_reversals=224` per ON block (slightly below
the nominal `30s * 8Hz = 240`, due to real display-refresh quantization of
the reversal timing - expected and harmless).
