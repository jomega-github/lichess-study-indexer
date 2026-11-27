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

## Installation

```bash
pip install -e .
```

## Project Structure

```text
src/lichess_study_indexer/
    build/              Build and processing commands.
    config/             Configuration files, schemas, and validation utilities.
    config_templates/   Template configuration files.

scripts/                Command wrappers.
```

## Design Principles

The project is built around several core principles:

- Schemas are authoritative.
- Validation failures are fatal.
- Inputs should be validated rather than repaired.
- Configuration and structure are defined explicitly.
- Generated outputs are derived from validated source data.

## Status

This repository should be considered experimental software intended
for use by the project author and early testers.

Documentation, testing, packaging, and workflow automation are still
evolving.

## License

See the LICENSE file for details.
