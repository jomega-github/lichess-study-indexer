import json
import subprocess

# Load identity table
with open("player_identity.json", "r", encoding="utf-8") as f:
    data = json.load(f)

names = data["names"]

ignore_list = names.get("ignore", [])
ignore = set(ignore_list)

# Get opponents
proc = subprocess.run(
    ["python", "find_HowToWinAtChess_opponents.py"],
    capture_output=True,
    text=True,
    check=True
)

opponents = set(line.strip() for line in proc.stdout.splitlines() if line.strip())

# Compare
already_ignored = sorted(opponents & ignore)
not_ignored = sorted(opponents - ignore)

print("Already ignored:")
for name in already_ignored:
    print("  " + name)

print("\nNot ignored:")
for name in not_ignored:
    print("  " + name)

if not_ignored:
    print("\nERROR: Missing ignore entries:")
    for name in not_ignored:
        print("  " + name)
    raise SystemExit(1)
