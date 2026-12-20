#!/usr/bin/env python3
"""
Orbital Docking Mission Game
============================
Rendezvous with a space station using RCS thrusters. Kill your relative
velocity, align with the docking port and make a gentle capture — arrive
too fast and you crash; waste fuel and you drift away.

Physics: simplified 2-D relative motion (Clohessy-Wiltshire style drift
is approximated with a small orbital coupling term).

Author: Shabd Vyas — AI Engineer (https://shabdvyas.in)
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field


@dataclass
class Spacecraft:
    # Position relative to the station docking port, metres.
    x_m: float = -420.0     # along-track
    y_m: float = 180.0      # radial (above/below station orbit)
    vx_ms: float = 1.6
    vy_ms: float = -0.4
    fuel: float = 100.0     # percent RCS propellant
    docked: bool = False
    crashed: bool = False
    burns: int = 0
    delta_v_used: float = 0.0
    log: list[str] = field(default_factory=list)

    @property
    def range_m(self) -> float:
        return math.hypot(self.x_m, self.y_m)

    @property
    def speed_ms(self) -> float:
        return math.hypot(self.vx_ms, self.vy_ms)

    def burn(self, dvx: float, dvy: float) -> None:
        """Fire RCS thrusters; cost is proportional to delta-v."""
        dv = math.hypot(dvx, dvy)
        cost = dv * 6.0
        if cost > self.fuel:
            scale = self.fuel / cost if cost else 0.0
            dvx, dvy, dv = dvx * scale, dvy * scale, dv * scale
            cost = self.fuel
        self.vx_ms += dvx
        self.vy_ms += dvy
        self.fuel -= cost
        self.burns += 1
        self.delta_v_used += dv

    def step(self, dt: float) -> None:
        # Weak orbital coupling: radial offset slowly feeds along-track drift.
        self.vx_ms += 0.000012 * self.y_m * dt
        self.vy_ms += -0.000008 * self.y_m * dt
        self.x_m += self.vx_ms * dt
        self.y_m += self.vy_ms * dt


class Autopilot:
    """Proportional-navigation style docking controller."""

    def __init__(self, max_approach_ms: float = 2.2) -> None:
        self.max_approach_ms = max_approach_ms

    def desired_velocity(self, ship: Spacecraft) -> tuple[float, float]:
        """Approach speed shrinks as range closes (safe corridor)."""
        rng_m = ship.range_m
        speed = min(self.max_approach_ms, 0.25 + rng_m / 160.0)
        if rng_m < 0.01:
            return 0.0, 0.0
        return -ship.x_m / rng_m * speed, -ship.y_m / rng_m * speed

    def control(self, ship: Spacecraft, dt: float) -> str:
        dvx_des, dvy_des = self.desired_velocity(ship)
        err_x, err_y = dvx_des - ship.vx_ms, dvy_des - ship.vy_ms
        # Only burn when the velocity error is worth correcting (saves fuel).
        if math.hypot(err_x, err_y) < 0.06:
            return "coast"
        gain = 0.55
        ship.burn(err_x * gain, err_y * gain)
        return f"RCS burn Δv={math.hypot(err_x, err_y) * gain:.2f} m/s"


def approach_phase(range_m: float) -> str:
    """Name the rendezvous phase for a given range to the station."""
    if range_m > 300:
        return "far rendezvous"
    if range_m > 100:
        return "closing approach"
    if range_m > 25:
        return "proximity operations"
    if range_m > 3:
        return "final approach corridor"
    return "capture zone"


def check_capture(ship: Spacecraft) -> str | None:
    if ship.range_m > 3.0:
        return None
    if ship.speed_ms <= 0.35:
        ship.docked = True
        return "✅ Soft capture! Docking clamps engaged."
    ship.crashed = True
    return (f"💥 Hard impact at {ship.speed_ms:.2f} m/s — "
            f"docking ring damaged!")


def fly_mission(seed: int = 3, dt: float = 4.0, max_time_s: float = 3600) -> Spacecraft:
    rng = random.Random(seed)
    ship = Spacecraft(
        x_m=-420.0 + rng.uniform(-30, 30),
        y_m=180.0 + rng.uniform(-25, 25),
        vx_ms=1.6, vy_ms=-0.4,
    )
    autopilot = Autopilot()
    print("=" * 68)
    print("ORBITAL DOCKING MISSION — rendezvous with Station Aurora")
    print(f"Start: range {ship.range_m:.0f} m, relative speed "
          f"{ship.speed_ms:.2f} m/s, RCS fuel {ship.fuel:.0f}%")
    print("Capture limits: within 3 m at ≤ 0.35 m/s")
    print("=" * 68)
    t = 0.0
    while t < max_time_s and not (ship.docked or ship.crashed):
        action = autopilot.control(ship, dt)
        ship.step(dt)
        t += dt
        outcome = check_capture(ship)
        if int(t) % 80 == 0 or outcome:
            print(f"t={t:6.0f} s | range {ship.range_m:7.1f} m | "
                  f"rel. speed {ship.speed_ms:4.2f} m/s | "
                  f"pos ({ship.x_m:7.1f}, {ship.y_m:6.1f}) | "
                  f"fuel {ship.fuel:4.0f}% | {approach_phase(ship.range_m)} | {action}")
        if outcome:
            print("\n" + outcome)
            break
        if ship.fuel <= 0 and ship.range_m > 50:
            print("\n⛽ RCS fuel exhausted — drifting away from the station.")
            break
    print("\n" + "=" * 68)
    status = ("DOCKED 🛰️" if ship.docked else
              "CRASHED 💥" if ship.crashed else "MISSION ABORTED")
    print(f"Result: {status} | time {t / 60:.1f} min | burns {ship.burns} | "
          f"Δv used {ship.delta_v_used:.2f} m/s | fuel left {ship.fuel:.0f}%")
    if ship.docked:
        score = int(ship.fuel * 10 + max(0, 600 - t) )
        print(f"Mission score: {score} (fuel efficiency + speed bonus)")
    return ship


def main() -> None:
    fly_mission()


if __name__ == "__main__":
    main()
