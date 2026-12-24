# Kepler prep tracker

A minimal checklist for the Dec 23 – Jan 6 plan. Tick the current day when you think you're done: a short journey of checks opens, one at a time, and the day only locks in if you pass them all. Nothing you'll be tested on is shown up front.

## Start it

From the repo root:

```
python tracker/run.py
```

It opens in your browser at http://127.0.0.1:8765. Press Ctrl+C in the terminal to stop it. Progress is saved after every action.

It needs Python 3.7+ (standard library only) and Icarus Verilog. If `iverilog` isn't on your PATH, set `IVERILOG_BIN` and `VVP_BIN` to the full paths of the two programs.

## The checks (revealed one at a time inside the journey)

| Check | How it passes |
| --- | --- |
| Design test | Your module is simulated against a hidden testbench. The exact module name, ports and behaviour are shown on the card. |
| Your testbench | Your testbench must print `PASS` (and no `FAIL` or `ERROR`) on your design. Some also get a broken design swapped in, and then your testbench must fail. |
| Quiz | One question at a time. A wrong answer ends the journey and the quiz restarts next time. The explanation appears if you miss the same quiz twice. |
| Gauntlet | 10 timed bug snippets, 60 seconds each, 8 needed. |
| Recording | You record yourself explaining a topic (minimum length). Only then is the checklist revealed, and you tick what you actually covered. Recordings stay on your computer. |
| Written, report, mock, summary, file | Minimum lengths, consistency checks on your Quartus numbers, and the 200-word limit for Bhumi. |

## Where things are saved

- `tracker/data/progress.json`: every check, attempt and note
- `tracker/data/recordings/`: your audio files
- `tracker/data/CONTEXT.md`: a summary written for Claude (current day, struggles, notes, parking lot). At the start of a session, ask Claude to read it.

`tracker/data/` is in `.gitignore`, so your recordings and notes don't go to GitHub.

## Files

- `run.py`: the server
- `content.py`: the locked plan, quizzes and checklists
- `graders.py`: the hidden testbenches and broken designs, kept as Python strings so your exercise folders only hold code you typed
- `static/index.html`: the page
