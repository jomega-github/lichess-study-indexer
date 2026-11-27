from pathlib import Path
import json
import re
from typing import Dict, List, Set


# ------------------------------------------------------------
# PATHS (updated to match your actual layout)
# ------------------------------------------------------------

PLAYER_INDEX_MD = Path("concept_index_output/player_index.md")
STUDY_INFO_JSON = Path("study_info.json")
CANONICAL_NAMES_JSON = Path("player_names.json")
OUTPUT_FILE = Path("concept_index_output/player_tag_mismatches.txt")


# ------------------------------------------------------------
# LOAD CANONICAL NAMES (JSON list)
# ------------------------------------------------------------

def load_canonical_names(path: Path) -> Set[str]:
    """
    player_names.json is a JSON list of canonical names.
    Example:
        ["Capablanca, Jose Raul", "Fischer, Robert", ...]
    """
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # Ensure it's a list of strings
    if not isinstance(data, list):
        raise ValueError("player_names.json must contain a JSON list of names")

    return {name.strip() for name in data if isinstance(name, str)}


# ------------------------------------------------------------
# LOAD STUDY INFO
# ------------------------------------------------------------

def load_study_info(path: Path) -> Dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------
# EXTRACT URLS FROM player_index.md
# ------------------------------------------------------------

URL_RE = re.compile(r"https://lichess\.org/study/[A-Za-z0-9]+/[A-Za-z0-9]+")

def extract_urls(path: Path) -> List[str]:
    chapter_urls: List[str] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            urls = URL_RE.findall(line)
            if urls:
                chapter_urls.append(urls[-1])  # last URL is the chapter URL
    return chapter_urls

# ------------------------------------------------------------
# MAP URL -> CHAPTER DICTIONARY
# ------------------------------------------------------------

def build_url_map(study_info: Dict) -> Dict[str, Dict]:
    url_map: Dict[str, Dict] = {}

    for study in study_info:
        chapters = study.get("chapters", [])
        for chapter in chapters:
            url = chapter.get("ChapterURL")
            if url:
                url_map[url] = chapter

    return url_map


# ------------------------------------------------------------
# MAIN LOGIC
# ------------------------------------------------------------

def main() -> None:
    canonical = load_canonical_names(CANONICAL_NAMES_JSON)
    study_info = load_study_info(STUDY_INFO_JSON)
    url_map = build_url_map(study_info)
    urls = extract_urls(PLAYER_INDEX_MD)

    mismatches: List[str] = []

    for url in urls:
        chapter = url_map.get(url)
        if chapter is None:
            mismatches.append(
                f"{url}\nERROR: URL not found in study_info.json\n"
            )
            continue

        white = chapter.get("White", "").strip()
        black = chapter.get("Black", "").strip()

        if white not in canonical:
            mismatches.append(
                f"{url}\nWhite tag: {white}\ndoes not match any known name\n"
            )

        if black not in canonical:
            mismatches.append(
                f"{url}\nBlack tag: {black}\ndoes not match any known name\n"
            )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as out:
        for entry in mismatches:
            out.write(entry + "\n")

    print(f"Wrote {len(mismatches)} mismatches to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
