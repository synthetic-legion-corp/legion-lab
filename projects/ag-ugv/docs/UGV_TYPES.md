# The six UGV types

All types are simulation-only algorithm packages on one shared core
(field simulator, row following, coverage planning, mission state machine,
fail-safe SAFE_HOLD). Names approved by Alexander, 2026-12-30.

1. **Legion Scout** — scouting/monitoring. Simulated sensing, crop-health
   and weed-hotspot mapping. Lowest risk; perception reused by all others.
2. **Legion Weeder** — mechanical weeding. Weed/crop discrimination,
   crop-avoidance margins; uncertain → tool lifts, never guesses near crop.
3. **Legion Seeder** — precision seeding. Spacing/depth control logic,
   skip/double detection. Simulation proves control logic, not germination.
4. **Legion Sampler** — soil sampling. Grid/zone missions, digest-pinned
   sample chain of custody.
5. **Legion Sprayer** — precision-treatment targeting, **simulation only
   and gated**. Simulated nozzle on/off decisions on synthetic data,
   no-spray buffer enforcement. No chemicals, rates, or deployment logic;
   anything beyond simulation needs owner approval + regulatory review.
6. **Legion Carrier** — harvest transport/logistics. Routing, docking,
   load-limit and battery-reserve dispatch. Picking mechanisms out of scope.

Build/merge priority follows this order; contributors may propose
algorithms for any type.
