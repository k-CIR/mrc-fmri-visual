#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Checkerboard visual localizer.

Block design: alternating full-field contrast-reversing checkerboard (ON)
and central fixation (OFF) blocks. Runs for exactly 6 minutes.
"""

import os
import serial
import numpy as np
from psychopy import visual, core, event, data, logging, gui

# =========================
# CONFIG
# =========================
N_CYCLES = 6            # number of OFF+ON cycles
BLOCK_DUR = 30.0        # seconds per block (so 6 * (30 + 30) = 360s = 6 min)
REVERSAL_HZ = 8         # checkerboard contrast reversals per second
TRIGGER_PORT = 'COM3'
TRIGGER_BAUD = 57600

_thisDir = os.path.dirname(os.path.abspath(__file__))
os.chdir(_thisDir)
if not os.path.isdir('data'):
    os.makedirs('data')

expName = 'checkerboard'

# =========================
# PARTICIPANT INFO / DATA FILE
# =========================
expInfo = {'participant': '', 'session': '001'}
dlg = gui.DlgFromDict(expInfo, title=expName, sortKeys=False)
if not dlg.OK:
    core.quit()
expInfo['date'] = data.getDateStr()

filename = os.path.join('data', '%s_%s_%s' % (expInfo['participant'], expName, expInfo['date']))
thisExp = data.ExperimentHandler(
    name=expName, extraInfo=expInfo,
    dataFileName=filename, savePickle=True, saveWideText=True
)
logFile = logging.LogFile(filename + '.log', level=logging.INFO)

# =========================
# WINDOW
# =========================
win = visual.Window(fullscr=True, color='black', units='height', screen=0)
globalClock = core.Clock()


def saveAndQuit():
    """Save whatever block data has been collected so far, then exit.

    Used at normal end-of-experiment as well as on an early stop (e.g.
    escape), so a run cut short still produces a usable partial
    .csv/.psydat alongside the .log. thisExp.abort() is called *after*
    saving (never before) purely to stop ExperimentHandler's
    atexit-registered save hook from re-saving (and creating a
    collision-renamed duplicate file) once core.quit() exits the
    process.
    """
    thisExp.saveAsWideText(filename + '.csv')
    thisExp.saveAsPickle(filename)
    thisExp.abort()
    win.close()
    core.quit()


# =========================
# STARTUP TRIGGER
# (same routine as the emotion task: keyboard 's', or serial 's' / ASCII 115
# on COM3 @ 57600 baud; falls back to keyboard-only if the port can't be opened)
# =========================
def waitForStartTrigger(win, port=TRIGGER_PORT, baudrate=TRIGGER_BAUD, keyList=('s',)):
    ser = None
    try:
        ser = serial.Serial(port, baudrate, timeout=0)
    except Exception as err:
        logging.warning('Trigger: could not open serial port %s (%s) - keyboard only' % (port, err))
    triggerText = visual.TextStim(win, text='Waiting for start trigger (press S)...', color='white', height=0.03)
    event.clearEvents()
    triggered = False
    triggerSource = None
    while not triggered:
        triggerText.draw()
        win.flip()
        keys = event.getKeys(keyList=list(keyList) + ['escape'])
        if 'escape' in keys:
            saveAndQuit()
        elif keys:
            triggered = True
            triggerSource = 'keyboard'
        if not triggered and ser is not None and ser.in_waiting > 0:
            if 115 in ser.read(ser.in_waiting):
                triggered = True
                triggerSource = 'serial'
    if ser is not None:
        ser.close()
    # Explicit, source-agnostic marker so the .log timestamp of this line
    # can always be used as t=0 for the scan. A keyboard trigger is also
    # auto-logged separately (as "Keypress: s") by PsychoPy's event
    # module, but a serial trigger otherwise produces no log line at all -
    # this makes the .log usable as a scan-relative timing reference
    # regardless of trigger source.
    logging.data('Scanner trigger received (source=%s)' % triggerSource)


waitForStartTrigger(win)
expStart = globalClock.getTime()

# =========================
# STIMULI
# =========================
# built from a plain numpy array (rather than visual.RadialStim) so this has
# no dependency on optional plugins (e.g. psychopy-visionscience) that may or
# may not be installed
CHECKER_GRID = 8  # 8x8 squares across the field
checkerArray = (np.indices((CHECKER_GRID, CHECKER_GRID)).sum(axis=0) % 2) * 2 - 1
checkerboard = visual.ImageStim(
    win, image=checkerArray, units='norm', size=(2, 2),
    interpolate=False, contrast=1, autoLog=False
)
fixation = visual.TextStim(win, text='+', color='red', height=0.05, autoLog=False)

reversalInterval = 1.0 / REVERSAL_HZ

# =========================
# BLOCK LOOP
# =========================
blockClock = core.Clock()
flipClock = core.Clock()
blockIndex = 0

for cycle in range(N_CYCLES):
    for condition in ('OFF', 'ON'):
        blockOnset = globalClock.getTime() - expStart
        thisExp.addData('block_index', blockIndex)
        thisExp.addData('cycle', cycle)
        thisExp.addData('condition', condition)
        thisExp.addData('onset', blockOnset)

        blockClock.reset()
        flipClock.reset()
        contrast = 1
        nReversals = 0
        endNow = False

        while blockClock.getTime() < BLOCK_DUR:
            if condition == 'ON':
                if flipClock.getTime() >= reversalInterval:
                    contrast *= -1
                    checkerboard.contrast = contrast
                    nReversals += 1
                    flipClock.reset()
                checkerboard.draw()
            fixation.draw()
            win.flip()

            if event.getKeys(keyList=['escape']):
                endNow = True
                break

        blockOffset = globalClock.getTime() - expStart
        thisExp.addData('offset', blockOffset)
        thisExp.addData('n_reversals', nReversals)
        thisExp.nextEntry()
        blockIndex += 1

        if endNow:
            saveAndQuit()

# =========================
# END EXPERIMENT
# =========================
saveAndQuit()
