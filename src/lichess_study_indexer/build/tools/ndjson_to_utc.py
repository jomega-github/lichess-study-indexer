import json
from datetime import datetime, timezone

INPUT_FILE = "jomega.ndjson"
OUTPUT_FILE = "jomega_UTC.ndjson"

def ms_to_utc_string(ms):
    """Convert Unix epoch milliseconds to formatted UTC string."""
    dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)

    # Format with full microseconds and AM/PM
    base = dt.strftime("%A, %B %d, %Y at %I:%M:%S.%f %p")

    # Remove leading zero from day
    base = base.replace(" 0", " ")

    # Remove leading zero from hour (12-hour clock)
    # Example: "07:" → "7:"
    if base[base.find(" at ") + 4] == "0":
        base = base[:base.find(" at ") + 4] + base[base.find(" at ") + 5:]

    # Trim microseconds from .xxxxxx to .xxx
    # Find the dot before microseconds
    dot = base.find(".")
    if dot != -1:
        # Keep 3 digits after the dot
        base = base[:dot + 4] + base[base.find(" ", dot):]

    return base

def process_ndjson():
    with open(INPUT_FILE, "r", encoding="utf-8") as infile, \
         open(OUTPUT_FILE, "w", encoding="utf-8") as outfile:

        for line in infile:
            line = line.strip()
            if not line:
                continue

            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            created_ms = obj.get("createdAt")
            updated_ms = obj.get("updatedAt")

            if isinstance(created_ms, int):
                obj["createdAtUTC"] = ms_to_utc_string(created_ms)

            if isinstance(updated_ms, int):
                obj["updatedAtUTC"] = ms_to_utc_string(updated_ms)

            outfile.write(json.dumps(obj, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    process_ndjson()
