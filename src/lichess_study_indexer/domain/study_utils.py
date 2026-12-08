def extract_study_ids(
        studies: list[dict[str, Any]],
) -> list[str]:
    return [
        study[StudiesListSchema.Struct.STUDY_ID]
        for study in studies
    ]
