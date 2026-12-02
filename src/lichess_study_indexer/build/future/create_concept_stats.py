# This file contains the analysis layer only. Writers do no analysis.
import json
from io import write_json
from pathlib import Path
from typing import Dict, Any, List, Set


# ------------------------------------------------------------
# Schema constants
# ------------------------------------------------------------
from schema_concept_stats import (
    CONCEPT_STATS_CONCEPTS,
    CONCEPT_STATS_STUDIES,
    CONCEPT_STATS_COLLECTIONS,
    CONCEPT_STATS_TOTALS,

    CONCEPT_STATS_NAME,
    CONCEPT_STATS_TYPE,
    CONCEPT_STATS_GROUP,
    CONCEPT_STATS_ALIAS_HIT_LABEL,
    CONCEPT_STATS_DEFINITION,
    CONCEPT_STATS_ALIASES,
    CONCEPT_STATS_TOTAL_HITS,
    CONCEPT_STATS_STUDY_IDS,
    CONCEPT_STATS_CHAPTERS,

    CONCEPT_STATS_CHAPTER_STUDY_ID,
    CONCEPT_STATS_CHAPTER_NUMBER,
    CONCEPT_STATS_CHAPTER_URL,
    CONCEPT_STATS_CHAPTER_NAME,
    CONCEPT_STATS_CHAPTER_ALIAS_HITS,

    CONCEPT_STATS_STUDY_ID,
    CONCEPT_STATS_STUDY_NAME,
    CONCEPT_STATS_STUDY_OWNER,
    CONCEPT_STATS_STUDY_VISIBILITY,
    CONCEPT_STATS_STUDY_TYPE,
    CONCEPT_STATS_STUDY_COLLECTION,
    CONCEPT_STATS_STUDY_CLASSIFICATION,
    CONCEPT_STATS_STUDY_CONCEPTS,
    CONCEPT_STATS_STUDY_TOTAL_CONCEPTS,
    CONCEPT_STATS_STUDY_TOTAL_HITS,

    CONCEPT_STATS_STUDY_CONCEPT_TOTAL_HITS,
    CONCEPT_STATS_STUDY_CONCEPT_CHAPTERS,

    CONCEPT_STATS_COLLECTION_NAME,
    CONCEPT_STATS_COLLECTION_STUDIES,
    CONCEPT_STATS_COLLECTION_TOTAL_CONCEPTS,
    CONCEPT_STATS_COLLECTION_TOTAL_HITS,

    CONCEPT_STATS_TOTAL_CONCEPTS,
    CONCEPT_STATS_TOTAL_STUDIES,
    CONCEPT_STATS_TOTAL_COLLECTIONS,
    CONCEPT_STATS_TOTAL_HITS,
)


# ------------------------------------------------------------
# Paths and IO
# ------------------------------------------------------------
from paths import (
    USER_IR_DIRNAME,
    CONCEPT_STATS_FILENAME,
)


# ------------------------------------------------------------
# Loaders for raw inputs
# ------------------------------------------------------------
from loaders import (
    load_collections,
    load_concepts,
    load_study_info_concepts,
)


# ------------------------------------------------------------
# Alias normalization helpers
# ------------------------------------------------------------
def normalize_text(s: str) -> str:
    s = s.lower()
    s = s.replace("\u00a0", " ")
    s = s.replace("\u200b", "")
    s = s.replace("\u200c", "")
    s = s.replace("\u200d", "")
    s = s.replace("vs.", "vs")
    s = s.replace("versus", "vs")
    s = " ".join(s.split())
    return s.strip()


def generate_alias_variants(alias: str) -> Set[str]:
    variants: Set[str] = set()
    base = normalize_text(alias)
    variants.add(base)

    if "vs" in base:
        variants.add(base.replace("vs", "vs."))
        variants.add(base.replace("vs", "versus"))

    if "versus" in base:
        variants.add(base.replace("versus", "vs"))
        variants.add(base.replace("versus", "vs."))

    variants.add(base.replace(".", ""))
    variants.add(base.replace(",", ""))
    variants.add(base.replace(":", ""))

    return {normalize_text(v) for v in variants}


# ------------------------------------------------------------
# Load raw inputs and prepare initial structures
# ------------------------------------------------------------

def load_raw_inputs(workspace: Path) -> Dict[str, Any]:
    """
    Load COLLECTIONS_FILENAME, CONCEPTS_FILENAME, and
    STUDY_INFO_CONCEPTS_FILENAME.
    Return a dict containing all raw inputs.
    """

    collections = load_collections(workspace)
    concepts_root = load_concepts(workspace)
    study_info = load_study_info_concepts(workspace)

    return {
        COLLECTIONS_TOP_LEVEL_KEY: collections,
        "concepts_root": concepts_root,
        "study_info": study_info,
    }


def build_alias_to_concept_map(concepts_root: Dict[str, Any]) -> Dict[str, str]:
    """
    Build alias -> canonical concept name mapping.
    """

    alias_to_concept: Dict[str, str] = {}

    for entry in concepts_root.get("concepts", []):
        cname = entry.get("name", "").strip()
        if not cname:
            continue

        aliases = entry.get("aliases", [])
        for alias in aliases:
            for variant in generate_alias_variants(alias):
                alias_to_concept[variant] = cname

    return alias_to_concept


def initialize_ir_structures(
    concepts_root: Dict[str, Any],
    collections: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create the initial empty IR structure for CONCEPT_STATS_FILENAME
    No hits or stats are populated yet.
    """

    # Concepts section
    concepts_section: Dict[str, Any] = {}
    for entry in concepts_root.get("concepts", []):
        cname = entry.get("name", "").strip()
        if not cname:
            continue

        concepts_section[cname] = {
            CONCEPT_STATS_NAME: cname,
            CONCEPT_STATS_TYPE: entry.get("type", ""),
            CONCEPT_STATS_GROUP: entry.get("group", "None"),
            CONCEPT_STATS_ALIAS_HIT_LABEL: entry.get("alias_hit_label", ""),
            CONCEPT_STATS_DEFINITION: entry.get("definition", ""),
            CONCEPT_STATS_ALIASES: entry.get("aliases", []),

            CONCEPT_STATS_TOTAL_HITS: 0,
            CONCEPT_STATS_STUDY_IDS: [],
            CONCEPT_STATS_CHAPTERS: [],
        }

    # Studies section (initially empty; populated later)
    studies_section: Dict[str, Any] = {}

    # Collections section (initially empty; populated later)
    collections_section: Dict[str, Any] = {}
    for cname, cdata in collections.items():
        collections_section[cname] = {
            CONCEPT_STATS_COLLECTION_NAME: cname,
            CONCEPT_STATS_COLLECTION_STUDIES: [],
            CONCEPT_STATS_COLLECTION_TOTAL_CONCEPTS: 0,
            CONCEPT_STATS_COLLECTION_TOTAL_HITS: 0,
        }

    # Totals section (populated at the end)
    totals_section: Dict[str, Any] = {
        CONCEPT_STATS_TOTAL_CONCEPTS: 0,
        CONCEPT_STATS_TOTAL_STUDIES: 0,
        CONCEPT_STATS_TOTAL_COLLECTIONS: 0,
        CONCEPT_STATS_TOTAL_HITS: 0,
    }

    return {
        CONCEPT_STATS_CONCEPTS: concepts_section,
        CONCEPT_STATS_STUDIES: studies_section,
        CONCEPT_STATS_COLLECTIONS: collections_section,
        CONCEPT_STATS_TOTALS: totals_section,
    }


# ------------------------------------------------------------
# Study classification
# ------------------------------------------------------------

def classify_studies(
    study_info: List[Dict[str, Any]],
    collections: Dict[str, Any]
) -> Dict[str, str]:
    """
    Compute classification for each study:
        UNANNOTATED
        NONCOURSE
        COURSE
        FUTURE_COURSE
    """

    # Build study_id -> list of collection types
    collection_map: Dict[str, List[str]] = {}
    for cname, cdata in collections.items():
        ctype = cdata.get("type", "").strip()  # "course" or "future"
        for sid in cdata.get("study_ids", []):
            collection_map.setdefault(sid, []).append(ctype)

    classification: Dict[str, str] = {}

    for study in study_info:
        sid = study.get("id", "")

        # 1. UNANNOTATED
        if not study.get("is_annotated_study", False):
            classification[sid] = "UNANNOTATED"
            continue

        # 2. NONCOURSE
        if sid not in collection_map:
            classification[sid] = "NONCOURSE"
            continue

        ctypes = collection_map[sid]

        # 3. COURSE overrides FUTURE_COURSE
        if "course" in ctypes:
            classification[sid] = "COURSE"
        elif "future" in ctypes:
            classification[sid] = "FUTURE_COURSE"
        else:
            classification[sid] = "NONCOURSE"

    return classification


# ------------------------------------------------------------
# Filtering
# ------------------------------------------------------------

def filter_allowed_studies(
    study_info: List[Dict[str, Any]],
    classification: Dict[str, str],
    collections: Dict[str, Any],
    include_types: List[str],
    show_all_studies: bool,
    only_collection: str
) -> Set[str]:
    """
    Determine which studies are allowed based on:
        - visibility (unless show_all_studies)
        - classification
        - include_types
        - only_collection
    """

    allowed: Set[str] = set()

    # Visibility + classification + include_types
    for study in study_info:
        sid = study.get("id", "")
        if not sid:
            continue

        # Visibility filter
        if not show_all_studies and study.get("visibility") != "PUBLIC":
            continue

        # Classification filter
        if classification.get(sid) not in include_types:
            continue

        allowed.add(sid)

    # Restrict to a single collection if requested
    if only_collection:
        if only_collection not in collections:
            print(f"Warning: collection '{only_collection}' not found in collections.json")
            return set()

        collection_studies = set(collections[only_collection].get("study_ids", []))
        allowed = allowed.intersection(collection_studies)

    return allowed


# ------------------------------------------------------------
# Populate concept -> study -> chapter mapping
# ------------------------------------------------------------

def populate_concept_hits(
    ir: Dict[str, Any],
    study_info: List[Dict[str, Any]],
    alias_to_concept: Dict[str, str],
    allowed_study_ids: Set[str]
) -> None:
    """
    Populate:
        ir["concepts"][cname]["chapters"]
        ir["concepts"][cname]["studies"]
        ir["concepts"][cname]["total_hits"]
    """

    concepts_section = ir[CONCEPT_STATS_CONCEPTS]

    for study in study_info:
        sid = study.get("id", "")
        if sid not in allowed_study_ids:
            continue

        chapters = study.get("chapters", [])
        for ch in chapters:
            alias_hits = ch.get("alias_hits", [])
            if not alias_hits:
                continue

            # Deduplicate chapters by ChapterURL
            chapter_url = ch.get("ChapterURL", "")
            chapter_number = ch.get("Chapter_number", 0)
            chapter_name = ch.get("ChapterName", "")

            for alias in alias_hits:
                canonical = alias_to_concept.get(alias)
                if not canonical:
                    continue

                concept_entry = concepts_section.get(canonical)
                if concept_entry is None:
                    continue

                # Append chapter entry
                concept_entry[CONCEPT_STATS_CHAPTERS].append({
                    CONCEPT_STATS_CHAPTER_STUDY_ID: sid,
                    CONCEPT_STATS_CHAPTER_NUMBER: chapter_number,
                    CONCEPT_STATS_CHAPTER_URL: chapter_url,
                    CONCEPT_STATS_CHAPTER_NAME: chapter_name,
                    CONCEPT_STATS_CHAPTER_ALIAS_HITS: alias_hits,
                })

                # Append study id if not already present
                if sid not in concept_entry[CONCEPT_STATS_STUDY_IDS]:
                    concept_entry[CONCEPT_STATS_STUDY_IDS].append(sid)

                # Increment total hits
                concept_entry[CONCEPT_STATS_TOTAL_HITS] += 1


# ------------------------------------------------------------
# Populate per-study stats
# ------------------------------------------------------------

def populate_study_stats(
    ir: Dict[str, Any],
    study_info: List[Dict[str, Any]],
    classification: Dict[str, str],
    allowed_study_ids: Set[str]
) -> None:
    """
    Populate:
        ir["studies"][sid] = {
            id, name, owner, visibility, study_type,
            collection, classification,
            concepts: { cname: { total_hits, chapters } },
            total_concepts,
            total_hits
        }
    """

    studies_section = ir[CONCEPT_STATS_STUDIES]
    concepts_section = ir[CONCEPT_STATS_CONCEPTS]

    # Build reverse mapping: concept -> list of chapter entries
    concept_chapters_by_study: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}

    for cname, centry in concepts_section.items():
        for ch in centry[CONCEPT_STATS_CHAPTERS]:
            sid = ch[CONCEPT_STATS_CHAPTER_STUDY_ID]
            if sid not in allowed_study_ids:
                continue
            concept_chapters_by_study.setdefault(sid, {}).setdefault(cname, []).append(ch)

    # Populate study entries
    for study in study_info:
        sid = study.get("id", "")
        if sid not in allowed_study_ids:
            continue

        # Basic keys
        studies_section[sid] = {
            CONCEPT_STATS_STUDY_ID: sid,
            CONCEPT_STATS_STUDY_NAME: study.get("name", ""),
            CONCEPT_STATS_STUDY_OWNER: study.get("owner", ""),
            CONCEPT_STATS_STUDY_VISIBILITY: study.get("visibility", ""),
            CONCEPT_STATS_STUDY_TYPE: study.get("study_type", ""),
            CONCEPT_STATS_STUDY_COLLECTION: study.get("collection", ""),
            CONCEPT_STATS_STUDY_CLASSIFICATION: classification.get(sid, ""),
            CONCEPT_STATS_STUDY_CONCEPTS: {},
            CONCEPT_STATS_STUDY_TOTAL_CONCEPTS: 0,
            CONCEPT_STATS_STUDY_TOTAL_HITS: 0,
        }

        # Concept stats for this study
        per_study_concepts = concept_chapters_by_study.get(sid, {})
        total_concepts = 0
        total_hits = 0

        for cname, chapters in per_study_concepts.items():
            chapter_numbers = [
                ch[CONCEPT_STATS_CHAPTER_NUMBER] for ch in chapters
            ]

            studies_section[sid][CONCEPT_STATS_STUDY_CONCEPTS][cname] = {
                CONCEPT_STATS_STUDY_CONCEPT_TOTAL_HITS: len(chapters),
                CONCEPT_STATS_STUDY_CONCEPT_CHAPTERS: chapter_numbers,
            }

            total_concepts += 1
            total_hits += len(chapters)

        studies_section[sid][CONCEPT_STATS_STUDY_TOTAL_CONCEPTS] = total_concepts
        studies_section[sid][CONCEPT_STATS_STUDY_TOTAL_HITS] = total_hits


# ------------------------------------------------------------
# Populate per-collection stats
# ------------------------------------------------------------

def populate_collection_stats(
    ir: Dict[str, Any],
    collections: Dict[str, Any],
    allowed_study_ids: Set[str]
) -> None:
    """
    Populate:
        ir["collections"][cname] = {
            name,
            studies,
            total_concepts,
            total_hits
        }
    """

    collections_section = ir[CONCEPT_STATS_COLLECTIONS]
    studies_section = ir[CONCEPT_STATS_STUDIES]

    for cname, cdata in collections.items():
        entry = collections_section.get(cname)
        if entry is None:
            continue

        # Filter studies to allowed ones
        allowed_studies = [
            sid for sid in cdata.get("study_ids", [])
            if sid in allowed_study_ids
        ]
        entry[CONCEPT_STATS_COLLECTION_STUDIES] = allowed_studies

        # Compute totals
        total_concepts = 0
        total_hits = 0

        for sid in allowed_studies:
            sdata = studies_section.get(sid)
            if sdata is None:
                continue

            total_concepts += sdata.get(CONCEPT_STATS_STUDY_TOTAL_CONCEPTS, 0)
            total_hits += sdata.get(CONCEPT_STATS_STUDY_TOTAL_HITS, 0)

        entry[CONCEPT_STATS_COLLECTION_TOTAL_CONCEPTS] = total_concepts
        entry[CONCEPT_STATS_COLLECTION_TOTAL_HITS] = total_hits


# ------------------------------------------------------------
# Populate totals
# ------------------------------------------------------------

def populate_totals(ir: Dict[str, Any]) -> None:
    """
    Populate:
        ir["totals"] = {
            total_concepts,
            total_studies,
            total_collections,
            total_hits
        }
    """

    concepts_section = ir[CONCEPT_STATS_CONCEPTS]
    studies_section = ir[CONCEPT_STATS_STUDIES]
    collections_section = ir[CONCEPT_STATS_COLLECTIONS]
    totals_section = ir[CONCEPT_STATS_TOTALS]

    # Count concepts, studies, collections
    totals_section[CONCEPT_STATS_TOTAL_CONCEPTS] = len(concepts_section)
    totals_section[CONCEPT_STATS_TOTAL_STUDIES] = len(studies_section)
    totals_section[CONCEPT_STATS_TOTAL_COLLECTIONS] = len(collections_section)

    # Sum total hits across all concepts
    total_hits = 0
    for cname, centry in concepts_section.items():
        total_hits += centry.get(CONCEPT_STATS_TOTAL_HITS, 0)

    totals_section[CONCEPT_STATS_TOTAL_HITS] = total_hits


# ------------------------------------------------------------
# Write concept_stats.json
# ------------------------------------------------------------

def write_ir(workspace: Path, ir: Dict[str, Any]) -> None:
    """
    Write:
        workspace / USER_IR_DIRNAME / concept_stats.json
    """

    output_path = workspace / USER_IR_DIRNAME / CONCEPT_STATS_FILENAME
    write_json(output_path, ir)


# ------------------------------------------------------------
# Build the full IR
# ------------------------------------------------------------

def build_ir(workspace: Path) -> Dict[str, Any]:
    """
    Execute all analysis steps in correct order and return
    the fully populated IR dict for CONCEPT_STATS_FILENAME.
    """

    # Load raw inputs
    raw = load_raw_inputs(workspace)
    collections = raw[COLLECTIONS_TOP_LEVEL_KEY]
    concepts_root = raw[CONCEPT_STATS_CONCEPTS]
    study_info = raw["study_info"]

    # Alias normalization
    alias_to_concept = build_alias_to_concept_map(concepts_root)

    # Initialize IR structure
    ir = initialize_ir_structures(concepts_root, collections)

    # Classification
    classification = classify_studies(study_info, collections)

    # Filtering
    # include_types and only_collection will be parameters later
    # For now, use defaults matching old script behavior
    include_types = ["COURSE", "FUTURE_COURSE", "NONCOURSE"]
    show_all_studies = False
    only_collection = ""

    allowed_study_ids = filter_allowed_studies(
        study_info,
        classification,
        collections,
        include_types,
        show_all_studies,
        only_collection,
    )

    # Concept -> study -> chapter mapping
    populate_concept_hits(
        ir,
        study_info,
        alias_to_concept,
        allowed_study_ids,
    )

    # Per-study stats
    populate_study_stats(
        ir,
        study_info,
        classification,
        allowed_study_ids,
    )

    # Per-collection stats
    populate_collection_stats(
        ir,
        collections,
        allowed_study_ids,
    )

    # Totals
    populate_totals(ir)

    return ir


# ------------------------------------------------------------
# main()
# ------------------------------------------------------------

def main():
    workspace = Path(".").resolve()

    ir = build_ir(workspace)
    write_ir(workspace, ir)


if __name__ == "__main__":
    main()
