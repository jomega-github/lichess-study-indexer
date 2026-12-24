def load_indentation_path(path: Path) -> Any:
    if path.exists():
        return read_json(path)
    indentation_file = indentation_path()
    print(f"{path} not found.\n"
          f"Using {indentation_file}.")
    return read_json(indentation_file)


def load_concepts_path(path: Path) -> Any:
    if path.exists():
        return read_json(path)
    concepts_file = concepts_path()
    print(f"{path} not found.\n"
          f"Using {concepts_file}.")
    return read_json(concepts_file)


def load_collections_path(path: Path) -> Any:
    if path.exists():
        return read_json(path)
    raise FileNotFoundError(
        f"{path} not found."
    )


def load_study_info_concepts_path(path: Path) -> Any:
    return read_json(path)


def output_dir_path() -> Path:
    return output_path("")
