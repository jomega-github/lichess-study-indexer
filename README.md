# lichess-study-indexer

Tools for indexing, validating, and processing Lichess studies.

## Alpha Release

This project is currently in **alpha**.

The architecture, configuration files, schemas, validators, command
names, workspace layout, and generated outputs may change without
notice. Backward compatibility is not guaranteed at this stage.

The project is being actively developed and refined as new validation,
indexing, and reporting features are added.

## Purpose

The project provides tooling for:

- Downloading and processing Lichess study data.
- Validating project configuration files.
- Building intermediate representations from study data.
- Generating reference outputs.
- Producing study and concept metrics.
- Creating glossary, table-of-contents, concept-index, player-index,
  and opening-index outputs.
- Producing validated JSON outputs suitable for further analysis.

The primary outputs of the pipeline are validated JSON files and
reference documents generated from those files.

## Requirements

- Python 3.9 or later.
- A shell capable of running Python commands (PowerShell, Command Prompt,etc.)

## Installation

Clone the repository:

```bash
git clone https://github.com/yourname/lichess-study-indexer.git
cd lichess-study-indexer
```

Install the package:
```bash
pip install -e .
```

## Workspace Requirements

The workspace directory must be created outside of the cloned
`lichess-study-indexer` repository.

Pipeline commands will refuse to run from within the package
directory tree.

Example:

```text
C:\Projects\
├── lichess-study-indexer\
└── workspace\
```

## Quick Start

```bash
cd workspace
initialize_workspace
```

Edit `config/auth.json` and provide your Lichess username and API token.

```bash
build_verify
```

## Design Principles

The project is built around several core principles:

- Schemas are authoritative.
- Validation failures are fatal.
- Inputs should be validated rather than repaired.
- Configuration and structure are defined explicitly.
- Generated outputs are derived from validated source data.

## Status

This project is intended for the project author and early testers.

It should not yet be considered production-ready software.

Documentation, testing, packaging, and workflow automation are still
evolving.

## License

See the LICENSE file for details.
