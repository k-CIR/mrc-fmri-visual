# Checkerboard task

PsychoPy task script for fMRI scanning sessions: a full-field,
contrast-reversing checkerboard visual localizer: alternating OFF
(fixation only) / ON (flickering checkerboard) blocks, 6 cycles,
30s/block, exactly 6 minutes. See `checkerboard_task.py` for the full
implementation and timing parameters.

## Installation

This task requires [PsychoPy](https://www.psychopy.org/) and a couple of
small dependencies, listed in `requirements.txt`. The PsychoPy version is
pinned (`psychopy==2026.2.5`) for reproducibility - the script was written
and tested against this version, and PsychoPy has a history of breaking
changes between releases, so pinning avoids behavior/timing drift on a
fresh install. Bump the pin deliberately (and re-test) if you need a newer
PsychoPy. The recommended way to set this up is a dedicated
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
   > PsychoPy has many dependencies (wxPython, pyglet, etc.) and installing
   > it via `pip` inside a conda env is the standard approach. If you hit
   > build errors for `wxPython` on Linux, install it from conda-forge
   > first: `conda install -c conda-forge wxpython`, then re-run the
   > `pip install` above.
4. Verify the install:
   ```
   python -c "import psychopy; import serial; import numpy; print('OK')"
   ```

## Running

```
conda activate checkerboard
python checkerboard_task.py
```

A dialog box asks for the participant ID and session number before the
task window opens. The task then waits for a scanner start trigger
(keyboard key `s`, or a serial trigger on `COM3` at `57600` baud) before
stimulus timing begins, falling back to keyboard-only triggering if the
serial port can't be opened - no scanner hardware is required to test the
task. Press `escape` at any time to stop early; whatever blocks have been
completed so far are still saved (see Output below).

## What it's for

Unlike `nback` (a cognitive working-memory task requiring attention and
button responses), this is a **passive visual localizer** - its only job
is to reliably drive a strong BOLD response in early visual cortex. A
high-contrast, rapidly flickering checkerboard is one of the most robust
stimuli known in fMRI: it produces an unusually strong, reliable response
compared to almost any other stimulus. This is useful for:

1. **Scanner/pipeline sanity check** - if a flickering checkerboard
   doesn't produce clear visual-cortex activation (ON > OFF), something
   is wrong with the setup (stimulus timing, subject not looking at the
   screen, trigger/timing misalignment, coil placement, etc.) before you
   even look at the "real" experimental data.
2. **Subject-specific ROI definition** - gives a reliable,
   individually-localized patch of visual cortex to use as a region of
   interest in other analyses.
3. **HRF characterization** - the response is strong and reproducible
   enough to estimate/sanity-check the hemodynamic response function per
   subject or per scanner.

## Why the specific design choices

- **Block design, not event-related** (6 cycles of 30s OFF + 30s ON):
  maximizes SNR for a simple "is this region active or not" question -
  sustained 30s blocks let the slow BOLD response fully rise and plateau,
  making the ON/OFF contrast large and easy to detect even with modest
  data/power.
- **8Hz reversal rate** (`REVERSAL_HZ`): checkerboard contrast-reversal
  around 4-8Hz empirically produces near-maximal V1 BOLD response - a
  long-established standard in the literature, not arbitrary.
- **Full-field 8x8 pattern**, not a wedge/ring: this localizes visual
  cortex generally, rather than doing retinotopic mapping (which would
  need wedges/rings at different positions to map the visual field onto
  cortex point-by-point).
- **Central fixation cross present during both ON and OFF blocks**: keeps
  the participant's eyes anchored centrally throughout, so the ON/OFF
  contrast isolates the checkerboard's effect rather than being
  confounded by eye movements or by the fixation dot itself
  appearing/disappearing.
- **No task, no response required**: purely passive viewing, which is the
  point - it isolates pure visual-sensory-driven activity without
  decision-making, working-memory, or motor-response confounds (unlike
  `nback`).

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
