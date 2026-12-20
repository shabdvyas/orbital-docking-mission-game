# Orbital Docking Mission Game

![Python](https://img.shields.io/badge/Python-3.x-blue)

Rendezvous and dock with a space station using RCS thrusters — manage relative velocity and fuel for a gentle capture instead of a crash.

## Features

- 2-D relative-motion physics with orbital drift coupling
- RCS burns cost fuel proportional to delta-v; partial burns when fuel runs low
- Autopilot with a safe approach corridor: speed shrinks as range closes
- Capture rules: dock within 3 m at ≤ 0.35 m/s, faster means a hard impact
- Mission log, delta-v accounting and efficiency score; non-interactive demo

## How to run

```bash
python3 orbital_docking_mission_game.py
```

## Author

**Shabd Vyas — AI Engineer**
- Website: https://shabdvyas.in
- LinkedIn: https://www.linkedin.com/in/shabdvyas
