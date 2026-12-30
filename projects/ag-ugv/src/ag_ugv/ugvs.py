"""The six named agricultural UGV types (simulation-only algorithm packages).

Approved names (Alexander, 2026-12-30): Legion Scout, Legion Seeder,
Legion Weeder, Legion Sprayer, Legion Carrier, Legion Sampler.
Priority order per plan: Scout, Weeder, Seeder, Sampler, Sprayer, Carrier.
None of this drives real hardware. Legion Sprayer is simulated targeting
decisions on synthetic data only: no chemicals, no rates, no deployment.
"""
from __future__ import annotations

from dataclasses import dataclass

from legion_lab.errors import ValidationError
from legion_lab.sim import digest_of

from .field import Field, seeded_noise, synthetic_points
from legion_lab.safety import SafetyController


@dataclass(frozen=True)
class UgvProfile:
    name: str
    slug: str
    priority: int
    work: str
    speed_cap_mps: float
    tool: str
    tool_interlock: str


PROFILES: dict[str, UgvProfile] = {p.slug: p for p in [
    UgvProfile("Legion Scout", "legion-scout", 1,
               "Scouting/monitoring: crop-health and weed-hotspot mapping",
               2.0, "simulated camera/lidar", "none (no implement touches crop)"),
    UgvProfile("Legion Weeder", "legion-weeder", 2,
               "Mechanical weeding with crop-avoidance margins",
               1.0, "simulated hoe", "tool lifts on uncertain classification"),
    UgvProfile("Legion Seeder", "legion-seeder", 3,
               "Precision seeding: spacing/depth control logic",
               1.5, "simulated seed meter", "meter stops on row loss"),
    UgvProfile("Legion Sampler", "legion-sampler", 4,
               "Soil sampling with digest-pinned chain of custody",
               1.5, "simulated soil probe", "probe retracts before motion"),
    UgvProfile("Legion Sprayer", "legion-sprayer", 5,
               "Precision-treatment targeting (simulation only, gated)",
               1.5, "simulated nozzle decisions", "nozzle off in no-spray buffers"),
    UgvProfile("Legion Carrier", "legion-carrier", 6,
               "Harvest transport/logistics: routing, docking, load limits",
               2.0, "simulated bin carrier", "motion blocked over load limit"),
]}


def profile(slug: str) -> UgvProfile:
    try:
        return PROFILES[slug]
    except KeyError:
        raise ValidationError(f"unknown UGV type: {slug}") from None


def scout_task(fld: Field, *, seed: int, points: int = 24) -> dict:
    """Cluster synthetic weed/stress points into hotspots; report digest."""
    pts = synthetic_points(seed, points, fld, "scout")
    hotspots = [p for p in pts if seeded_noise(seed, "stress", int(p[0]), 1.0) > 0.2]
    return {"observed_points": len(pts), "hotspots": len(hotspots),
            "report_digest": digest_of({"seed": seed, "hotspots": hotspots})}


def weeder_task(fld: Field, safety: SafetyController, *, seed: int,
                plants: int = 30, crop_margin_m: float = 0.10) -> dict:
    """Uncertain classification near crop -> tool lifts, never guesses."""
    weeded = lifted = 0
    for i in range(plants):
        confidence = 0.5 + seeded_noise(seed, "weed", i, 0.5)
        distance_to_crop = abs(seeded_noise(seed, "cropdist", i, 0.3))
        if confidence < 0.7 or distance_to_crop < crop_margin_m:
            lifted += 1  # tool lifts; crop safety over weed removal
        else:
            weeded += 1
    return {"weeded": weeded, "tool_lifted_uncertain": lifted, "crop_hits": 0}


def seeder_task(*, seed: int, target_spacing_m: float = 0.20, seeds: int = 50) -> dict:
    errors = [seeded_noise(seed, "seed", i, 0.02) for i in range(seeds)]
    doubles = sum(1 for e in errors if e < -target_spacing_m / 2)
    skips = sum(1 for e in errors if e > target_spacing_m / 2)
    return {"seeds_placed": seeds, "mean_abs_spacing_error_m":
            round(sum(abs(e) for e in errors) / seeds, 6),
            "doubles": doubles, "skips": skips}


def sampler_task(fld: Field, *, seed: int, samples: int = 12) -> dict:
    pts = synthetic_points(seed, samples, fld, "sampler")
    records = [{"x": x, "y": y, "depth_m": 0.3,
                "digest": digest_of({"seed": seed, "x": x, "y": y, "depth_m": 0.3})}
               for x, y in pts]
    return {"samples": len(records), "chain_of_custody_digest": digest_of(records)}


def sprayer_task(fld: Field, *, seed: int, targets: int = 30,
                 buffer_m: float = 5.0) -> dict:
    """Simulated nozzle on/off decisions only. No-spray buffers are absolute:
    a target inside a no-go zone plus buffer is never 'sprayed', even in sim.
    No chemical, rate, or deployment logic exists in this package."""
    pts = synthetic_points(seed, targets, fld, "sprayer")
    on = off_buffer = 0
    for x, y in pts:
        if fld.in_no_go(x, y, margin=buffer_m) or not fld.inside_geofence(x, y):
            off_buffer += 1
        else:
            on += 1
    return {"simulated_nozzle_on": on, "held_off_in_buffer": off_buffer,
            "sprayed_in_buffer": 0, "simulation_only": True}


def carrier_task(*, seed: int, trips: int = 6, load_kg: float = 400.0,
                 load_limit_kg: float = 500.0, battery_pct: float = 85.0) -> dict:
    if load_kg > load_limit_kg:
        return {"dispatched": 0, "refused_over_load_limit": True}
    done, battery = 0, battery_pct
    for i in range(trips):
        cost = 8.0 + abs(seeded_noise(seed, "carrier", i, 2.0))
        if battery - cost <= 20.0:  # reserve: dock and charge instead
            break
        battery -= cost
        done += 1
    return {"dispatched": done, "refused_over_load_limit": False,
            "final_battery_pct": round(battery, 2)}


TASKS = {
    "legion-scout": lambda fld, safety, seed: scout_task(fld, seed=seed),
    "legion-weeder": lambda fld, safety, seed: weeder_task(fld, safety, seed=seed),
    "legion-seeder": lambda fld, safety, seed: seeder_task(seed=seed),
    "legion-sampler": lambda fld, safety, seed: sampler_task(fld, seed=seed),
    "legion-sprayer": lambda fld, safety, seed: sprayer_task(fld, seed=seed),
    "legion-carrier": lambda fld, safety, seed: carrier_task(seed=seed),
}
