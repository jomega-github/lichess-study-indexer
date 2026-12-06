#!/usr/bin/env python3

"""
Print a chapter summary.

Reads:
    - study_info_concepts.json

Outputs one line per study/chapter with fields separated by the "|"
character, including study URL, name, owner, visibility, 
annotated, WIP status, clone status, and study type.
"""

import json

from lichess_study_indexer.config.schema_study_info_concepts import (
    StudyInfoConceptsSchema,
)


def main():
    with open("ir/study_info_concepts.json", "r", encoding="utf-8") as f:
        root = json.load(f)
        studies = root[StudyInfoConceptsSchema.TopLevel.KEY]

        print("study_url | name | owner | visibility | annotated | is_wip "
              "| is_clone | study_type")
        for study in studies:
            study_id = study[StudyInfoConceptsSchema.Struct.ID]
            study_url = f"https://lichess.org/study/{study_id}"
            name = study[StudyInfoConceptsSchema.Struct.NAME]
            owner = study[StudyInfoConceptsSchema.Struct.OWNER]
            visibility = study[StudyInfoConceptsSchema.Struct.VISIBILITY]
            annotated = study[StudyInfoConceptsSchema.Struct.IS_ANNOTATED_STUDY]
            is_wip = study[StudyInfoConceptsSchema.Struct.IS_WIP_STUDY]
            is_clone = study[StudyInfoConceptsSchema.Struct.IS_CLONE_STUDY]
            study_type = study[StudyInfoConceptsSchema.Struct.STUDY_TYPE]
            print(f"{study_url} | {name} | {owner} | {visibility} "
                  f"| {annotated} | {is_wip} | {is_clone} | {study_type}")

if __name__ == "__main__":
    main()
