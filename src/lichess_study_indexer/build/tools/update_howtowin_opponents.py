import json
import subprocess
from pathlib import Path

IDENTITY_PATH = "player_identity.json"

# Load identity table
with open(IDENTITY_PATH, "r", encoding="utf-8") as f:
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

# Determine missing names
missing = sorted(opponents - ignore)

if not missing:
    print("All HowToWinAtChess opponents are already in ignore.")
    raise SystemExit(0)

print("Appending missing ignore entries:")
for name in missing:
    print("  " + name)
    ignore_list.append(name)

# Write updated identity table
names["ignore"] = sorted(ignore_list)

with open(IDENTITY_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("\nUpdated player_identity.json.")
