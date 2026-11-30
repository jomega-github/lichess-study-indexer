#!/usr/bin/env python3


"""
Print a study summary.

Reads:
    - study_info_concepts.json

Outputs one line per study with fields separated by the "|"
character, including study URL, name, visibility, WIP status,
clone status, and study type.
"""

import json

def main():
    with open("ir/study_info_concepts.json", "r", encoding="utf-8") as f:
        root = json.load(f)
        studies = root["studies"]

        print("study_url | name | visibility | is_wip | is_clone| study_type")
        for study in studies:
            study_id = study["id"]
            study_url = f"https://lichess.org/study/{study_id}"
            name = study["name"]
            visibility = study["visibility"]
            is_wip = study["is_wip_study"]
            is_clone = study["is_clone_study"]
            study_type = study["study_type"]
            print(f"{study_url} | {name} | {visibility} | {is_wip} | {is_clone} | {study_type}")

if __name__ == "__main__":
    main()
