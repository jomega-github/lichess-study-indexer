# schema_index.py
# schema syntax and semantics as top level documentation.

# First we need variables from paths.py.
from paths import (
    TEMPLATE_DIR,                        # directory containing templates
    USER_CONFIG_DIRNAME,                 # the user's config directory
    USER_INPUT_DIRNAME,                  # the user's input directory
    USER_IR_DIRNAME,                     # the user's ir directory
    USER_LOGS_DIRNAME,                   # the user's logs directory
    USER_METRICS_DIRNAME,                # the user's metrics directory
    USER_OUTPUT_DIRNAME,                 # the user's output directory
    AUTH_FILENAME,                       # authentication filename
    INDENTATION_FILENAME,                # indentation filename
    DEAD_STUDIES_FILENAME,               # dead studies filename
    ODDS_GAME_FENS_FILENAME,             # odds games fens filename
    CONCEPTS_FILENAME,                   # concepts filename
    PLAYER_IDENTITY_FILENAME,            # player identity filename
    OWNED_STUDIES_LIST_FILENAME,         # user owned studies list filename
    OWNED_PUBLIC_STUDIES_LIST_FILENAME,  # user owned public studies list filename
    OWNED_STUDIES_PGN_FILENAME,          # user owned studies pgn filename
    STUDIES_LIST_FILENAME,               # all studies list filename
    COLLECTIONS_FILENAME,                # collections filename
    ALL_STUDIES_PGN_FILENAME,            # all studies pgn filename
    STUDY_INFO_BABY_FILENAME,            # study info baby filename
    GLOSSARY_FILENAME,                   # glossary filename
    PGN_BLOCKS_FILENAME,                 # pgn blocks filename
    STUDY_INFO_FILENAME,                 # study info filename
    STUDY_CLASSIFICATION_FILENAME,       # study classification filename
    STUDY_INFO_CONCEPTS_FILENAME,        # study info concepts filename
    CONCEPT_STATS_FILENAME,              # concept stats filename
    INDENTATION_PATH,                    # package indentation path
    DEAD_STUDIES_PATH,                   # package dead studies path
    ODDS_GAME_FENS_PATH,                 # package odds game fens path
    CONCEPTS_PATH,                       # package concepts path
    PLAYER_IDENTITY_PATH,                # package player identity path
    STUDY_CLASSIFICATION_PATH,           # package study classification path
    INDENTATION_TEMPLATE_PATH,           # indentation template path
    DEAD_STUDIES_TEMPLATE_PATH,          # dead studies template path
    AUTH_TEMPLATE_PATH,                  # authentication template path
    CONCEPTS_TEMPLATE_PATH,              # concepts template path
    PLAYER_IDENTITY_TEMPLATE_PATH,       # player identity template path
)
# semantics:
# There are no package fallback paths for AUTH_FILENAME or any
# script generated file.
# All these variables are strings.

# Second we need functions from json_utils.py.
from lichess_study_indexer.config.json_utils import (
    discover_working_directory, # (start: Path) -> Path:
                                # discover the user's working dir.
    check_cwd,                  # ():
                                # keep the user from running in the wrong place.
    read_json,                  # (path: Path) -> Any:
                                # A wrapper on json.load to give better messages.
    read_ndjson,                # (path: Path) -> List[Dict[str, Any]]:
                                # A function to read ndjson lines.
    read_text,                  # (path: Path) -> str:
                                # A wrapper on text reads.
    load_json,                  # (path: Path) -> Any:
                                # A wrapper for json.load.
    write_json,                 # (path: Path, data: Any) -> None:
                                # A wrapper for json.dump.
)

# Third we need functions from loaders.py.
from loaders import (
    # json loaders
    load_auth,                          # (workspace: Path) -> Dict[str, Any]:
    load_indentation,                   # (workspace: Path) -> Dict[str, Any]:
    load_dead_studies,                  # (workspace: Path) -> Set[str]:
    load_odds_game_fens,                # (workspace: Path) -> Dict[str, Any]:
    load_concepts,                      # (workspace: Path) -> Dict[str, Any]:
    load_player_identity,               # (workspace: Path) -> Dict[str, Any]:
    load_studies_list,                  # (workspace: Path) -> Dict[str, Any]:
    load_collections,                   # (workspace: Path) -> Dict[str, Any]:
    load_study_info_baby,               # (workspace: Path) -> Dict[str, Any]:
    load_study_info,                    # (workspace: Path) -> Dict[str, Any]:
    load_study_info_concepts,           # (workspace: Path) -> Dict[str, Any]:
    load_study_classification,          # (workspace: Path) -> Dict[str, Any]:
    load_pgn_blocks,                    # (workspace: Path) -> Dict[str, Any]:
    load_concept_stats,                 # (workspace: Path) -> Dict[str, Any]:
    # ndjson loaders
    load_owned_studies_metadata,        # (workspace: Path) -> List[Dict[str, Any]]:
    load_owned_studies_list,            # (workspace: Path) -> List[str]:
                                        # Return only the study IDs.
    load_owned_public_studies_metadata, # (workspace: Path) -> List[Dict[str, Any]]:
    load_owned_public_studies_list,     # (workspace: Path) -> List[str]:
    # Text loaders
    load_owned_studies_pgn,             # (workspace: Path) -> str:
    load_all_studies_pgn,               # (workspace: Path) -> str:
)

# Fourth we need variables from the schema files.

# schema_auth
# The AUTH_FILENAME json file is list with exactly two required str keys.
from schema_auth import (
    AUTH_USERNAME,             # str: The user's Lichess name.
    AUTH_API_TOKEN,            # str: The user's API_TOKEN.
    AUTH_ALLOWED_TOKEN_PREFIX, # str: The prefix of a token.
    AUTH_TOKEN_OLD_LENGTH,     # int: The old token length.
    AUTH_TOKEN_NEW_LENGTH,     # int: The new token length.
    AUTH_TOKEN_REGEX,          # str: A compiled regex used to verify a token's syntax.
)

# schema_indentation
# The INDENTATION_FILENAME json file is dict with str top level key
# INDENTATION_TOP_LEVEL_KEY and value a dictionary with key names as follows.
from schema_indentation import (
    INDENTATION_TOP_LEVEL_KEY,      # str: top level indentation key.
    # Key names.
    INDENTATION_INDENT_CHAR,        # str: indentation character.
    INDENTATION_INDENT_SPACE_AFTER, # int: amount of space after indent char.
    INDENTATION_LEVELS,             # dict[str,int]:indent levels for 0 through 10.
)
# semantics:
# INDENTATION_INDENT_CHAR is a single char - default " ".
# INDENTATION_INDENT_SPACE_AFTER default is 0
# INDENTATION_LEVELS looks something like
#      "levels": {
#       "0": 0,
#       "1": 2,
#       "2": 4,
#      etc.
# increasing levels of indentation.

# schema dead_studies
# The DEAD_STUDIES_FILENAME json file is a dict with top level key
# DEAD_STUDIES_TOP_LEVEL_KEY and value a list of study ids strings.
from schema_dead_studies import (
    DEAD_STUDIES_TOP_LEVEL_KEY,   # str: top level key.
)

# schema odds_game_fens
# The ODDS_GAME_FENS_FILENAME json file is a dict with top level key
# ODDS_GAME_FENS_TOP_LEVEL_KEY and value a list of FEN strings.
from schema_odds_game_fens import (
    ODDS_GAME_FENS_TOP_LEVEL_KEY, # str: top level key.
)
# semantics:

# schema concepts
# The CONCEPTS_FILENAME json file is a dict with top level key
# CONCEPTS_TOP_LEVEL_KEY and value a list of concept objects, which
# are dictionaries as follows.
from schema_concepts import (
    CONCEPTS_TOP_LEVEL_KEY,   # str: top level key.
    # Key names.
    CONCEPTS_NAME,            # str: canonical concept name.
    CONCEPTS_TYPE,            # str: the type of concept.
    CONCEPTS_GROUP,           # str: the group to which the concept belongs.
    CONCEPTS_ALIAS_HIT_LABEL, # str: the alias label used in output.
    CONCEPTS_DEFINITION,      # str: the definition of the concept.
    CONCEPTS_ALIASES,         # list[str]: the aliases for the concept.
    CONCEPTS_TYPE_NORMAL,     # str: a normal type concept.
    CONCEPTS_TYPE_GROUPED,    # str: a grouped type concept.
    CONCEPTS_ALLOWED_TYPES,   # list[str]: the allowed types.
    CONCEPTS_GROUP_NONE,      # str: the default type group.
)
# Semantics:
# The CONCEPTS_GROUP key is "None" or the name of a grouped concept. 

# schema player_identity
# The PLAYER_IDENTITY_FILENAME json file is a dict with top level key
# PLAYER_IDENTITY_TOP_LEVEL_KEY and value having keys as follows.
from schema_player_identity import (
    PLAYER_IDENTITY_TOP_LEVEL_KEY,  # str: top level key.
    # Key names.
    PLAYER_IDENTITY_CANONICAL_FULL, # dict[str,str]: key is the canonical name,
                                    # value is the normal surname last.
    PLAYER_IDENTITY_VARIANTS,       # dist[str,str]: key is the variant,
                                    # value is the canonical name.
    PLAYER_IDENTITY_AMATEURS,       # list[str]: list of amateur names.
    PLAYER_IDENTITY_IGNORE,         # list[str]: list of names to ignore.
)

# schema owned_studies_list
# The OWNED_STUDIES_LIST_FILENAME ndjson file has lines with keys as follows.
from schema_owned_studies_list import (
    OWNED_STUDIES_LIST_ID,         # str: Study id.
    OWNED_STUDIES_LIST_NAME,       # str: Study name. Authorative!
    OWNED_STUDIES_LIST_CREATED_AT, # int: Unix ms timestamp for created time.
    OWNED_STUDIES_LIST_UPDATED_AT, # int: Unix ms timestamp for last update time.
)


# schema owned_public_studies_list
# The OWNED_PUBLIC_STUDIES_LIST_FILENAME ndjson file has lines with keys
# as follows.
from schema_owned_public_studies_list import (
    OWNED_PUBLIC_STUDIES_LIST_ID,         # str: Study id.
    OWNED_PUBLIC_STUDIES_LIST_NAME,       # str: Study name. Authorative!
    OWNED_PUBLIC_STUDIES_LIST_CREATED_AT, # int: Unix ms timestamp for created time.
    OWNED_PUBLIC_STUDIES_LIST_UPDATED_AT, # int: Unix ms timestamp for last update time.
)

# schema studies_list
# The STUDIES_LIST_FILENAME json file is a list of strings that are study ids.
from schema_studies_list import (
    STUDIES_LIST_TOP_LEVEL_KEY, # str: top level key.
)

# schema collections
# collections map COLLECTIONS_COLLECTION_NAME to a list of study ids.
# The COLLECTIONS_FILENAME json file is a dict with string top level key
# COLLECTIONS_TOP_LEVEL_KEY and values a list of collection objects which
# are dict with keys given below.
from schema_collections import (
    COLLECTIONS_TOP_LEVEL_KEY,   # str: top level key.
    # Key names.
    COLLECTIONS_COLLECTION_NAME, # str: collection name.
    COLLECTIONS_TYPE,            # str: collection type.
    COLLECTIONS_STUDY_IDS,       # list[str]: List of study ids. Order is important!
    COLLECTIONS_COMMENT,         # (str, type(None)): Optional comment.
)

# schema study_info_baby
# The STUDY_INFO_BABY_FILENAME json file is a dict with top level key
# STUDY_INFO_BABY_TOP_LEVEL_KEY and value a list of study objects with
# keys as given below.
from schema_study_info_baby import (
    STUDY_INFO_BABY_TOP_LEVEL_KEY, # str: top level key.
    # Key names.
    STUDY_INFO_BABY_ID,            # str: study id.
    STUDY_INFO_BABY_OWNER,         # str: study owner.
    STUDY_INFO_BABY_NAME,          # str: study name.
    STUDY_INFO_BABY_CREATED_AT,    # int: Unix ms timestamp for created time.
    STUDY_INFO_BABY_UPDATED_AT,    # int: Unix ms timestamp for last update time.
    STUDY_INFO_BABY_VISIBILITY,    # str: VISIBILITY_PUBLIC or VISIBILITY_PRIVATE.
    # Visibility types. Not key names.
    VISIBILITY_PUBLIC,             # str: study is public.
    VISIBILITY_PRIVATE,            # str: study is private (i.e. "invite only" or
                                   # "unlisted".
)

# schema pgn_blocks
# The PGN_BLOCKS_FILENAME json file is a dict with top level key
# PGN_BLOCKS_TOP_LEVEL_KEY and value a list of PgnBlock objects
# with keys as given below.
from schema_pgn_blocks import (
    PGN_BLOCKS_TOP_LEVEL_KEY,        # str: top level key.
    # Key names.
    PGN_BLOCKS_PGN_TAGS,             # list[str]: A list of pgn tags.
    PGN_BLOCKS_COMMENT,              # str: All the comments combined.
    PGN_BLOCKS_HAS_MOVES,            # bool: True if the chapter has moves.
    PGN_BLOCKS_IS_ANNOTATED_CHAPTER, # bool: True if the chapter is annotated.
    PGN_BLOCKS_CHAPTER_TYPE,         # str: The type of the chapter.
                                     # "game", "game_fragment", "no_moves",
                                     # "odds_game", or variant name.
    PGN_BLOCKS_MAINLINE_NORMALIZED,  # str: The mainline SAN moves normalized.
    PGN_BLOCKS_MAINLINE_HASH,        # (str, type(None)):
                                     # SHA-1 digest or null if no moves.
)

# schema study_info
# The STUDY_INFO_FILENAME json file is a list of StudyInfo dicts.
# Those StudyInfo dicts contain a key STUDY_INFO_CHAPTERS that is a list
# of ChapterInfo dicts.
from schema_study_info import (
    # Study key names.
    STUDY_INFO_ID,                  # str: Study id.
    STUDY_INFO_NAME,                # str: Study name.
    STUDY_INFO_OWNER,               # str: Study owner.
    STUDY_INFO_CREATED_AT,          # int: Unix ms timestamp for created time.
    STUDY_INFO_UPDATED_AT,          # int: Unix ms timestamp for last update time.
    STUDY_INFO_VISIBILITY,          # str: VISIBILITY_PUBLIC, or VISIBILITY_PRIVATE
    STUDY_INFO_IS_ANNOTATED_STUDY,  # bool: True if any chapter in the study has
                                    # is_annotated_chapter true.
    STUDY_INFO_IS_WIP_STUDY,        # bool: Trued if the first chapter contains
                                    # [...WIP...].
    STUDY_INFO_STUDY_TYPE,          # str: Classification of the study.
    STUDY_INFO_IS_CLONE_STUDY,      # bool: True if the study is a clone.
    STUDY_INFO_CHAPTERS,            # List[ChapterInfo]: List of chapter dicts.
    # ChapterInfo key names.
    STUDY_INFO_CHAPTER_NUMBER,      # int: The chapter number in the study.
                                    # Starts at 1.
    STUDY_INFO_PGN_BLOCK_INDEX,     # int: The pgn block index. Starts at 0.
    STUDY_INFO_COMMENT,             # str: Combined comments.
    STUDY_INFO_HAS_MOVES,           # bool: True if the chapter has moves.
    STUDY_INFO_IS_ANNOTATED_CHAPTER,  # bool: True if the chapter is annotated.
    STUDY_INFO_CHAPTER_TYPE,          # str: The type of the chapter.
                                      # "game", "game_fragment", "no_moves",
                                      # "odds_game", or variant name.
    STUDY_INFO_MAINLINE_NORMALIZED,   # str: The mainline SAN moves normalized.
    STUDY_INFO_MAINLINE_HASH,         # (str, type(None)):
                                      # SHA-1 digest or null if no moves.
)

# schema study_info_concepts
# The STUDY_INFO_CONCEPTS_FILENAME json file is a list of StudyInfo objects.
# Those StudyInfo objects contain a key STUDY_INFO_CONCEPT_CHAPTERS that is a
# list of ChapterInfoConcept objects.
from schema_study_info_concepts import (
    # Study key names.
    STUDY_INFO_CONCEPTS_ID,                  # str: Study id.
    STUDY_INFO_NAME,                         # str: Study name.
    STUDY_INFO_CONCEPTS_OWNER,               # str: Study owner.
    STUDY_INFO_CONCEPTS_CREATED_AT,          # int: Unix ms timestamp for created time.
    STUDY_INFO_CONCEPTS_UPDATED_AT,          # int: Unix ms timestamp for last update time.
    STUDY_INFO_CONCEPTS_VISIBILITY,          # str: VISIBILITY_PUBLIC, or VISIBILITY_PRIVATE
    STUDY_INFO_CONCEPTS_IS_ANNOTATED_STUDY,  # bool: True if any chapter in the study has
                                             # is_annotated_chapter true.
    STUDY_INFO_CONCEPTS_IS_WIP_STUDY,        # bool: Trued if the first chapter contains
                                             # [...WIP...].
    STUDY_INFO_CONCEPTS_STUDY_TYPE,          # str: Classification of the study
    STUDY_INFO_CONCEPTS_IS_CLONE_STUDY,      # bool: True if the study is a clone.
    STUDY_INFO_CONCEPTS_CHAPTERS,            # List[ChapterInfo]: List of chapter dicts.
    # ChapterInfo key names.
    STUDY_INFO_CONCEPTS_CHAPTER_NUMBER,      # int: The chapter number in the study.
                                             # Starts at 1.
    STUDY_INFO_CONCEPTS_PGN_BLOCK_INDEX,     # int: The pgn block index. Starts at 0.
    STUDY_INFO_CONCEPTS_COMMENT,             # str: Combined comments.
    STUDY_INFO_CONCEPTS_HAS_MOVES,           # bool: True if the chapter has moves.
    STUDY_INFO_CONCEPTS_IS_ANNOTATED_CHAPTER,  # bool: True if the chapter is annotated.
    STUDY_INFO_CONCEPTS_CHAPTER_TYPE,          # str: The type of the chapter.
                                               # "game", "game_fragment", "no_moves",
                                               # "odds_game", or variant name.
    STUDY_INFO_CONCEPTS_MAINLINE_NORMALIZED,   # str: The mainline SAN moves normalized.
    STUDY_INFO_CONCEPTS_MAINLINE_HASH,         # (str, type(None)):
                                               # SHA-1 digest or null if no moves.
    STUDY_INFO_CONCEPTS_ALIAS_HITS,            # List[str]: The concepts in the chapter.
)

# schema study_classification
# The STUDY_CLASSIFICATION_FILENAME json file is a dict with multiple top level
# keys.
from schema_study_classification import (
    # Top level keys.
    STUDY_CLASSIFICATION_BOOK_TITLES,            # list: book titles.
    STUDY_CLASSIFICATION_INSTRUCTIONAL_PREFIXES, # list: instructional prefixes.
    STUDY_CLASSIFICATION_OPENING_PREFIXES,       # list: opening prefixes.
    STUDY_CLASSIFICATION_OPENING_REGEXES,        # list: opening regexes.
    STUDY_CLASSIFICATION_STUDY_RULES,            # dict: dict of study rules below.
    # study_rules subkeys
    STUDY_RULES_WIP_MARKERS,                     # list: list of wip markers.
    STUDY_RULES_CLONE_PREFIX,                    # str: clone prefix.
    STUDY_RULES_STUDY_TYPE_LABELS,               # dict: dict of type lables below.
    # study_type_labels subkeys
    STUDY_TYPE_LABEL_BOOK,                       # str: book label.
    STUDY_TYPE_LABEL_OPENING,                    # str: opening label.
    STUDY_TYPE_LABEL_INSTRUCTIONAL,              # str: instructional label.
    STUDY_TYPE_LABEL_OTHER,                      # str: other label.
)

# schema concept_stats
# The CONCEPT_STATS_FILENAME is a dict with multiple top level keys.
# {
#  "concepts": { ... },
#  "studies": { ... },
#  "collections": { ... },
#  "totals": { ... }
# }
from schema_concept_stats import (
    # Top level keys.
    CONCEPT_STATS_CONCEPTS,                  # str: concepts top level key.
    CONCEPT_STATS_STUDIES,                   # str: studies top level key.
    CONCEPT_STATS_COLLECTIONS,               # str: collections top level key.
    CONCEPT_STATS_TOTALS,                    # str: totals top level key.
    # Concept-level keys
    CONCEPT_STATS_NAME,                      # str: canonical concept name. Key for dict.
    CONCEPT_STATS_TYPE,                      # str: normal or grouped.
    CONCEPT_STATS_GROUP,                     # str: None or the grouped concept name.
    CONCEPT_STATS_ALIAS_HIT_LABEL,           # str: the alias label used in output.
    CONCEPT_STATS_DEFINITION,                # str: the definition of the concept.
    CONCEPT_STATS_ALIASES,                   # list[str]: the aliases for the concept.
    CONCEPT_STATS_TOTAL_HITS,                # int: total alias hits.
    CONCEPT_STATS_STUDY_IDS,                 # list[str]: list of study ids.
    CONCEPT_STATS_CHAPTERS,                  # list[chapters]: list of chapters that
                                             # have the concept.
    # Chapter entry keys (inside concept chapters)
    CONCEPT_STATS_CHAPTER_STUDY_ID,          # str: study containing the chapter.
    CONCEPT_STATS_CHAPTER_NUMBER,            # int: chapter number in the study.
    CONCEPT_STATS_CHAPTER_URL,               # str: chapter URL.
    CONCEPT_STATS_CHAPTER_NAME,              # str: chapter name.
    CONCEPT_STATS_CHAPTER_ALIAS_HITS,        # list[str]: alias hit names.
    # Study-level keys
    CONCEPT_STATS_STUDY_ID,                  # str: a study id. the key for the dict.
    CONCEPT_STATS_STUDY_NAME,                # str: study name.
    CONCEPT_STATS_STUDY_OWNER,               # str: study owner.
    CONCEPT_STATS_STUDY_VISIBILITY,          # str: study visibility.
    CONCEPT_STATS_STUDY_TYPE,                # str: classification of the study.
    CONCEPT_STATS_STUDY_COLLECTION,          # str: [TODO] should be a list.
    CONCEPT_STATS_STUDY_CLASSIFICATION,      # str: "UNANNOTATED", "NONCOURSE",
                                             # "COURSE", "FUTURE_COURSE"
    CONCEPT_STATS_STUDY_CONCEPTS,            # dict: [TODO]?
    CONCEPT_STATS_STUDY_TOTAL_CONCEPTS,      # int: total concepts?
    CONCEPT_STATS_STUDY_TOTAL_HITS,          # int total hits?
    # Per-study concept entry keys
    CONCEPT_STATS_STUDY_CONCEPT_TOTAL_HITS,  # int: total hits?
    CONCEPT_STATS_STUDY_CONCEPT_CHAPTERS,    # list[int]: list of chapters with this
                                             # concept.
    # Collection-level keys
    CONCEPT_STATS_COLLECTION_NAME,           # str: collection name key.
    CONCEPT_STATS_COLLECTION_STUDIES,        # list[str]: list of studies in collection.
    CONCEPT_STATS_COLLECTION_TOTAL_CONCEPTS, # int: total concepts in the collection.
    CONCEPT_STATS_COLLECTION_TOTAL_HITS,     # int: total alias hits in the collection.
    # Totals keys
    CONCEPT_STATS_TOTAL_CONCEPTS,            # int: grand total concepts.
    CONCEPT_STATS_TOTAL_STUDIES,             # int: grand total studies.
    CONCEPT_STATS_TOTAL_COLLECTIONS,         # int: grand total collections.
    CONCEPT_STATS_TOTAL_HITS,                # int: grand total hits.
)
