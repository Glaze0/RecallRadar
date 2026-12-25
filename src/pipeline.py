"""Rebuild everything in order, then record the key numbers.

Run with:  python -m src.pipeline "what you changed"
Add --quick to skip reloading the raw files when only a map changed:
           python -m src.pipeline --quick "what you changed"
"""
import subprocess
import sys

args = sys.argv[1:]
quick = "--quick" in args
label = " ".join(a for a in args if a != "--quick") or "rebuild"

steps = [
    ("Load the raw files", [sys.executable, "src/build_tables.py"]),
    ("Run the tests", [sys.executable, "-m", "pytest", "-q"]),
    ("Build the signals", [sys.executable, "-m", "src.build_signals"]),
    ("Record the numbers", [sys.executable, "-m", "src.summary", label]),
]
if quick:
    steps = steps[1:]

for name, command in steps:
    print(f"\n=== {name} ===", flush=True)
    if subprocess.run(command).returncode != 0:
        sys.exit(f"\nStopped: '{name}' failed. Fix the error above, then run the pipeline again.")
print("\nAll steps finished.")
