---
name: crash-review
description: Find out why this PC crashed and stop it from happening again. Starts by itself after every unexpected crash. Use also when Nicolas says the PC crashed, froze, or shut itself off.
---

# Crash review

The goal is that this crash cannot happen again. An explanation alone is not enough, and a fix for a guessed cause is worse than none: on 2026-12-29 one was reviewed, merged and called the cause, and the PC crashed again six hours later.

## Evidence

- `~/.local/state/black-box/history.md` holds every earlier crash, what was believed, and what turned out wrong. Read it first.
- `black-box crashes` lists the records. Review every one that `history.md` does not cover yet: crashes within an hour share one review. The end of a record shows the last seconds: temperature, power, GPU, and who was using what.
- `journalctl -k -b | grep "reset reason"` is the CPU's own account of the last restart. "thermal limit" is heat. Without it, look at `freeze-guard` and the kernel log at the end of `journalctl -b -1`.
- `heat-guard status`, and `journalctl -b -1 --user-unit heat-guard`.
- `heavy` keeps no history. What a session ran is in the transcripts: `~/.claude/projects`, `~/.codex/sessions`, in UTC.

## Judge

- Was every protection running at that moment: `cool-guard`, `heat-guard`, boost off? One that had stopped is the first suspect.
- Did a job run without `heavy`, or use more than it reserved, the GPU included? Check what a program really uses before naming it: the Dieter training was blamed for the GPU, and it is CPU only.
- Does the cause explain the earlier crashes too? Say what is confirmed and what is a guess.

## Act

If the cause is not confirmed, do not build another guard for a guess. Record what is missing to confirm it. If it is the hardware, say so plainly and what to do about it.

Otherwise fix it at the strongest level that works: firmware or service first, then a check in a tool, a written rule last. Test on the running PC without risking other sessions' work, and open a pull request.

Add the crash to `history.md`: time, cause, how sure, what changed. Correct older entries that this crash disproves.
