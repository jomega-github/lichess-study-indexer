# References Project Configuration Guide

This guide introduces the configuration and workspace model for
`lichess-study-indexer`. For installation instructions, see the
project's `README.md`.

## 1. Introduction

`lichess-study-indexer` retrieves Lichess studies, processes their
contents, and produces indexes, reports, and metrics. The installed
Python package supplies the commands and default configuration data. A
**workspace**, separate from the installed package, holds the user's
configuration, downloaded data, intermediate results, and generated
outputs.

Users can start with defaults and later customize study
classification, collections, runs, concepts, and other processing
rules.

## 2. Pipeline overview

Running `build_verify` orchestrates the pipeline. At a high level, it:

1. Initializes and validates the workspace and configuration.
2. Retrieves the user's Lichess study data.
3. Processes studies, chapters, annotations, and related metadata.
4. Applies collection membership and run selection rules.
5. Generates corpus-wide and run-specific reports and metrics.
6. Optionally compares generated outputs with a stored baseline when
verification is requested. See the [Baseline Verification Guide](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/baseline.md).

**Corpus-wide outputs** describe the processed study
corpus. **Run-specific outputs** describe the studies selected by
one named run. A run does not change the underlying source studies.

## 3. Workspace layout

A typical workspace uses these directories:

| Directory | Purpose |
| --- | --- |
| `config/` | User configuration and overrides |
| `input/` | Retrieved source data |
| `ir/` | Intermediate representations used by the pipeline |
| `output/` | Corpus-wide reports |
| `metrics/` | Corpus-wide metrics |
| `runs/<run>/output/` | Reports for a named run |
| `runs/<run>/metrics/` | Metrics for a named run |
| `logs/` | Logs, where applicable |

Create the workspace outside the extracted project directory. From
that workspace, run `initialize_workspace` before running the full
pipeline.

## 4. Configuration files and defaults

Configuration may come from JSON files supplied with the installed
package, files created during initialization, or user overrides under
the workspace's `config/` directory. Not every file is supplied or
overridden in the same way. Consult the corresponding schema and
loader/initializer for the precise precedence and fallback behavior.

In the source repository, package-supplied JSON files are under:

`src/lichess_study_indexer/config/`

The current package includes these defaults:

| Package JSON file | Purpose |
| --- | --- |
| `concepts.json` | Concept names, definitions, groups, and aliases |
| `dead_studies.json` | Known dead-study configuration |
| `indentation.json` | Indentation-related rules |
| `odds_game_fens.json` | Odds-game position definitions |
| `player_identity.json` | Player identity and exclusion rules |
| `runs.json` | Default run selection |
| `study_classification.json` | Study classification rules |

Other workspace configuration includes:

- `auth.json`: Lichess credentials; created for the workspace and
populated by the user. Keep the token private.

- `collections.json`: Collection definitions; initialized when needed,
including a default `My Studies` collection.

These two files are not among the seven package JSON defaults listed above.

## 5. Collections

A **collection** is a named, ordered group of study IDs. Collections
are defined in `config/collections.json` when a workspace override is
provided.

- The order of collections matters.
- The order of study IDs within a collection is the intended reading order.
- A study may belong to more than one collection.
- A collection can have a type, which runs can use as a filter.

If no collection file exists, the project can initialize a `My
Studies` collection for the user's studies. See
`schema_collections.py` and `initialize_collections_file` for the
exact structure and initialization behavior.

For a custom configuration, first decide which groups of studies are
useful, then assign names, types, and ordered study IDs.

## 6. Runs and study selection

A **run** is a named configuration that determines which studies
contribute to its reports and metrics. Runs are defined by
`runs.json`; the package supplies a default when there is no workspace
override.

Important selection fields include:

| Field | Meaning |
| --- | --- |
| `include_collections` | Select named collections, in the specified order |
| `include_collection_types` | Restrict selected collections by type |
| `include_study_types` | Restrict studies by type |
| `include_private` | Control inclusion of private studies |

Collection types may be defined by you in the collections.json file as
described in `schema_collections.py`.

Study types are defined in `schema_study_classification.py` as
"book", "opening", "instructional", and "other".

Runs also have identifying and enablement fields, defined in `schema_runs.py`.

### Selection rules

1. An empty `include_collections` list selects all collections in
`collections.json` order.
2. A nonempty list selects the named collections in the listed order.
3. A nonempty collection-type filter further restricts the selected collections.
4. A nonempty study-label filter further restricts studies.
5. `include_private: false` excludes private studies.
6. The run's filtered study list contains each selected study ID only
once, following selected collection traversal and study order.

A run referring to a nonexistent named collection is
invalid. Collections and runs must be considered together when
validating configuration.

The package's default public run selects all collections with empty
optional filters and excludes private studies.

### Example selection

Suppose `Beginner` and `Advanced` are collections and a study belongs
to both. A run naming `Beginner` alone selects that study through
`Beginner`, not through `Advanced`. If both collections are selected,
the study still appears only once in the run's unique filtered study
list, while reports that display collection membership can identify
both selected memberships.

For copyable JSON examples, use the exact keys and allowed values from
`schema_runs.py` and `schema_collections.py`.

## 7. How selection affects reports

Different reports serve different reading purposes, so their ordering
is not identical.

- **Table of contents:** Lists selected studies alphabetically by
name.  When multiple collections are selected, each study's membership
in those collections are listed.
- **Concept index:** Organizes concepts alphabetically and identifies
the studies and chapters where concepts were found. A shared study
is not duplicated merely because it belongs to multiple
collections.
- **Headers:** Run-specific reports identify the run filters used.
- **Visibility and classification:** Private studies and study-type
labels are shown according to the report's rules.

## 8. Other configuration areas

### Study classification

`study_classification.json` controls classification behavior. Refer to
`schema_study_classification.py` for its structure and accepted
values.

### Concepts

`concepts.json` defines canonical concepts, aliases, definitions, and
optional grouping relationships. Consult `schema_concepts.py` and
`validate_concepts.py` for naming, alias, and group constraints.

### Player identity

`player_identity.json` supports player identity normalization and
exclusions. Consult `schema_player_identity.py`.

### Indentation, dead studies, and odds-game positions

The corresponding JSON files are `indentation.json`,
`dead_studies.json`, and `odds_game_fens.json`. Their schema modules
and validators explain supported entries.

### Authentication

The workspace's `config/auth.json` holds the Lichess API token needed
for authenticated access. Do not publish this file or include its
token in issue reports or examples.

## 9. Schemas and validation

The schema source is in `src/lichess_study_indexer/config/` in the
extracted project directory and is also available in the [GitHub
repository](https://github.com/jomega-github/lichess-study-indexer/tree/main/src/lichess_study_indexer/config).

| Configuration | Schema module |
| --- | --- |
| `runs.json` | `schema_runs.py` |
| `collections.json` | `schema_collections.py` |
| `concepts.json` | `schema_concepts.py` |
| `study_classification.json` | `schema_study_classification.py` |
| `player_identity.json` | `schema_player_identity.py` |
| `indentation.json` | `schema_indentation.py` |
| `dead_studies.json` | `schema_dead_studies.py` |
| `odds_game_fens.json` | `schema_odds_game_fens.py` |
| `auth.json` | `schema_auth.py` |

Schema modules document field names, types, and intended
invariants. Validation scripts enforce rules at runtime, including
constraints that cannot be expressed by basic field types alone. When
a validator and this overview differ, investigate the implementation
before changing configuration.

## 10. Running and troubleshooting

From the workspace directory, after installing the package:

```cmd
initialize_workspace
build_verify
```

If initialization creates `config/auth.json` and requests credentials,
populate that file securely and rerun initialization before building.

Common problems to investigate:

- Missing or invalid configuration values.
- A run referring to a collection that does not exist.
- Filters that legitimately select no studies.
- Missing package-supplied JSON files, which may indicate a packaging defect.
- Running commands from the wrong working directory.

Read the validator's error message and correct the named file. Do not
edit the installed package's default JSON files to customize a
workspace.

## 11. Example Configurations

The following examples are abbreviated for readability. The ellipses
(...) represent additional study IDs and are not valid JSON syntax.

A newly initialized workspace has a collections.json file that looks like
this.

```json
{
    "collection_types": [
      {
        "type": "collection"
      }
    ],
    "collections": [
      {
        "collection_name": "My Studies",
        "type": "collection",
        "study_ids": [
          "abcdefgh",
          ...
        ],
        "comment": null
      }
    ]
}
```

and a runs.json file from the packaging install as this:

```json
{
    "runs": [
        {
            "name": "MyPublicStudies",
            "include_collections": ["My Studies"],
            "include_collection_types": [],
            "include_study_types": [],
            "enabled": true,
            "include_private": false
        }
    ]
}
```

Note that the run's "name" gives a short indication of what will be in
the reports. The only filtering specified in this run is that private
studies are not to be included, hence the "Public" in the name.

Later you might add a "type" called "course", and a new collection.

```json
{
    "collection_types": [
	{
	    "type": "collection"
	},
	{
	    "type": "course"
	}
    ],
    "collections": [
        {
            "collection_name": "My Studies",
            "type": "collection",
            "study_ids": [
              "abcdefgh",
              ...
            ],
            "comment": null
        },
	{
	    "collection_name": "Chess Master vs. Chess Amateur: Euwe and Meiden",
	    "type": "course",
	    "study_ids": [
		"niv0zfPO",
		"CBbAq8hw",
		"0YKgx0L1"
	    ]
	}
    ]
}
```

Each of these 3 study ids would also be in the "My Studies"
collection.

You could now create a runs.json that adds a run for the new collection.

```json
{
    "runs": [
        {
            "name": "Public",
            "enabled": true,
            "include_private": false,
            "include_study_types": [],
            "include_collection_types": [],
            "include_collections": []
        },
        {
            "name": "ChessMastervsChessAmateur",
            "enabled": true,
            "include_private": false,
            "include_study_types": [],
            "include_collection_types": [],
            "include_collections": [
                "Chess Master vs. Chess Amateur: Euwe and Meiden"
            ]
        }
    ]
}
```

The studies_list_filtered.json for the run "ChessMastervsChessAmateur"
would be

```json
[
  "niv0zfPO",
  "CBbAq8hw",
  "0YKgx0L1"
]
```

You can see the generated files for this run here [ChessMastervsChessAmateur](https://github.com/jomega-github/Lichess-Study/tree/master/reference/jomega/runs/ChessMastervsChessAmateur).

## 12. Further reference

The following resources provide additional information about using and
configuring the Lichess Study Indexer.

- [Project README](https://github.com/jomega-github/lichess-study-indexer):
Installation instructions, workspace initialization, and getting started.
- [Understanding the Lichess Study Indexer Pipeline](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/pipeline.md): A high-level overview of how the Lichess Study
Indexer processes studies and produces indexes, reports, and
metrics.
- [Baseline Verification
Guide](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/baseline.md): An explanation of how the pipeline can compare generated files
against a previously saved baseline version.
- [Configuration
Schemas](https://github.com/jomega-github/lichess-study-indexer/tree/main/src/lichess_study_indexer/config):
Definitions of configuration file structures, accepted values, and
validation rules.
- [Corpus concept glossary](https://github.com/jomega-github/Lichess-Study/blob/master/reference/jomega/output/glossary.md): The chess concepts glossary.
- Pipeline entry point: `src/lichess_study_indexer/build/build_verify.py`
- Validators: `src/lichess_study_indexer/build/validate_*.py`
- Report generators: `src/lichess_study_indexer/build/write_*.py`

For readers interested in the implementation,
`src/lichess_study_indexer/build/build_verify.py` defines the pipeline's
processing sequence and records the input and output file dependencies
of its steps.
