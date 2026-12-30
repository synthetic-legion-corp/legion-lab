"""CLI: python -m civilian_drones.cli --seed 42 [--fault wind|estop|lost_link]"""
import argparse, json
from .sim import run_flight
def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--fault", choices=["wind", "estop", "lost_link"], default=None)
    ap.add_argument("--purpose", default="mapping")
    a = ap.parse_args(argv)
    print(json.dumps(run_flight(a.seed, a.fault, purpose=a.purpose), indent=2, sort_keys=True))
if __name__ == "__main__": main()
