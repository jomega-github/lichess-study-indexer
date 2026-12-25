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

- Python 3.9 or later, with pip installed.
- A command-line interface capable of running Python commands.
- A Lichess account and API token.

MSYS2, Git, and a GitHub account are not required.

## Installation

Obtain the project from its public GitHub repository using your
preferred method, such as downloading a ZIP archive or cloning
the repository.

From the extracted project root, install the package:

```bash
python -m pip install .
```

Installation into a virtual environment may be necessary depending
on your Python distribution.

## Workspace Requirements

The workspace directory must be created outside of the
`lichess-study-indexer` source directory tree.

Pipeline commands will refuse to run from within the package
directory tree.

## Quick Start

Create a workspace in a location of your choice:

```bash
mkdir workspace
cd workspace
initialize_workspace
```

Edit `config/auth.json` and provide your Lichess username and
API token. Keep this file private.

Run the pipeline:

```bash
build_verify
```

The package supplies a default `runs.json` configuration if no
workspace override is provided.

## Generated Reports

The pipeline writes reports and metrics to the workspace:

- `output/` - Corpus-wide reports.
- `metrics/` - Corpus-wide metrics.
- `runs/<run>/output/` - Reports for a selected run.
- `runs/<run>/metrics/` - Metrics for a selected run.

Users may define their own runs by providing `config/runs.json`.

For details on how you can customize the configuration see the
[References Project Configuration Guide](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/configuration.md).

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
