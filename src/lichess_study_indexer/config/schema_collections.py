"""
Schema for collections.json.

Purpose:
    Organize studies into named collections.

Semantics:
    A collection represents a user-defined grouping of studies.
    Collection names are unique.

Structure:
    Defined by CollectionsSchema below.
"""

class CollectionsSchema:
    """
    Structure:
        {
            "collection_types": [
                {
                    "type": "course",
                    "display_in_toc": true
                },
                {
                    "type": "collection",
                    "display_in_toc": true
                },
                {
                    "type": "private",
                    "display_in_toc": false
                },
                ...
            ],

           "collections": [
               {
                   "collection_name",
                   "type",
                   "study_ids",
                   "comment"
               },
               ...
           ]
        }

    Invariants:
        - collections are groups of studies from the corpus.
        - both top-level keys must exist.
        - all required string values must not contain leading
          or trailing whitespace, nor be empty.
        - collection type names must be unique.
        - there must be at least one collection type.
        - for each collection type:
            - "type" is required.
            - "display_in_toc" is required and must be true or false.
        - collection names must be unique.
        - for each collection:
            - "collection_name", "type", and "study_ids" are required.
            - "type" must be one of the collection types.
            - "comment" is optional.
            - there must be at least one study_id.
            - study_ids must not have duplicates in a collection.
        - it is permitted to have a study id in multiple collections.
    Cross-file validation:
        - each study id must refer to a study present in the corpus.
        - every study present in the corpus must appear in at least
          one collection.
    """

    # ------------------------------------------------------------
    # Top-level keys
    # ------------------------------------------------------------
    class TopLevel:
        COLLECTION_TYPES = "collection_types" # list[CollectionTypeStruct]
        COLLECTIONS = "collections"           # list[CollectionStruct]
        REQUIRED_KEYS = {        
            COLLECTION_TYPES,
            COLLECTIONS,
        }
        OPTIONAL_KEYS = set()
        KEY_TYPES = {
            COLLECTION_TYPES: list,
            COLLECTIONS: list
        }

    # ------------------------------------------------------------
    # Collection Type
    # ------------------------------------------------------------
    class CollectionTypeStruct:
        TYPE = "type"                      # collection type name. 
        DISPLAY_IN_TOC = "display_in_toc"  # whether this collection type
                                           # appears in the TOC.

        # Required keys
        REQUIRED_KEYS = {
            TYPE,
            DISPLAY_IN_TOC,
        }

        # Optional keys
        OPTIONAL_KEYS = set()

        # Expected Python types
        KEY_TYPES = {
            TYPE: str,
            DISPLAY_IN_TOC: bool,
        }

    # ------------------------------------------------------------
    # Collection Struct
    # ------------------------------------------------------------
    class CollectionStruct:
        COLLECTION_NAME = "collection_name"  # the collection name. 
        TYPE = "type"                        # a collection type name.
        STUDY_IDS = "study_ids"              # study ids.
        COMMENT = "comment"                  # optional comment.

        # Required keys
        REQUIRED_KEYS = {
            COLLECTION_NAME,
            TYPE,
            STUDY_IDS,
        }

        # Optional keys
        OPTIONAL_KEYS = {
            COMMENT,
        }

        # Expected Python types
        KEY_TYPES = {
            COLLECTION_NAME: str,
            TYPE: str,
            STUDY_IDS: list,
            COMMENT: (str, type(None)),
        }
