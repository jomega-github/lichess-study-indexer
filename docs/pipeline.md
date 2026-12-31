# Understanding the Lichess Study Indexer Pipeline

This document provides a high-level overview of how the Lichess Study
Indexer processes studies and produces indexes, reports, and
metrics. It explains the main processing stages, how information flows
through the system, and how collections and runs determine the
generated results.

## 1. Purpose and scope

The Lichess Study Indexer is a tool for organizing, analyzing, and
indexing collections of Lichess chess studies. Its primary purpose is
to make the information contained in those studies easier to find,
navigate, and use as reference material.

The system retrieves study information and chess games from Lichess,
processes the games and their annotations, and produces a variety of
indexes, reports, and metrics. These include:

- Table of Contents: Organizes studies alphabetically.

- Concept Index: Identifies chess concepts referenced in study
annotations and provides links to the relevant studies and chapters.

- Player Index: Organizes games by player, making it easier to locate
games involving particular players.

- Opening Index: Organizes games by chess opening.

- Glossary: Provides definitions of chess concepts used by the
indexing system.

- Metrics: Summarizes information about studies and concept usage.

The pipeline separates the processing of the complete study collection
from the generation of reports for individual runs. Users can define
collections to organize studies of interest and runs to select
particular subsets for reporting.

The system is intended to help users explore and navigate existing
study material. It does not attempt to evaluate the quality of chess
moves or generate new chess analysis. Instead, it organizes
information already present in the studies and their annotations.

The following diagram illustrates the main stages of the pipeline.

```text
          Configuration and Lichess Studies
                         |
                         v
                 Corpus Processing
             Fetch, Parse, Classify,
                     Analyze
                         |
                         v
                Shared Corpus Data
                         |
                         v
                  Run Selection
              Collections and Filters
                         |
                         v
                 Per-Run Reports
              Indexes and Metrics
                         |
                         v
              Optional Verification
               Against Baselines
```

An important distinction is that corpus processing happens once,
while run selection and report generation happen separately for each
enabled run.


## 2. How the pipeline works

As described in the [README.md](https://github.com/jomega-github/lichess-study-indexer/blob/main/README.md), you begin by:

1. Downloading and installing **lichess-study-indexer** from GitHub.

2. Creating a *workspace* directory.

3. Running the **initialize_workspace** command.

4. Editing **config/auth.json** to provide your Lichess username and
API token.

5. Running **build_verify** to execute the pipeline.

The **build_verify** command coordinates the pipeline's processing steps.

**Initial configuration**

The first time the pipeline runs, it creates **config/collections.json**,
if that file does not already exist. The file initially contains a
collection named **My Studies**, listing the IDs of the studies owned by
the configured Lichess user.

The system also supplies a default **runs.json** configuration
containing a run named **MyPublicStudies**. This run selects the **My
Studies** collection and excludes private studies from its generated
reports.

Users can subsequently customize their collections and define
additional runs, as described in the configuration guide.

**Corpus processing**

The pipeline retrieves study information and chess games from Lichess,
then parses, classifies, and analyzes the study content.

The resulting information is stored in intermediate files that are
shared by all runs. Corpus-wide reports are written to the workspace's
top-level **output/** and **metrics/** directories.

**Run processing**

After corpus processing, the pipeline processes each enabled run.

A run determines which studies are included in its reports, based on
its configured collections and filters. The pipeline generates the
appropriate indexes and metrics in that run's own directories under
**runs/**.

This allows multiple runs to produce different reports from the same
processed corpus without fetching and analyzing the studies separately
for each run.

**Optional verification**

The pipeline can compare generated files against a previously saved
baseline version. This helps detect unexpected changes in the
results.

By default, a baseline comparison is performed when a baseline
directory is available. The --no-verify option allows the pipeline to
complete without comparing generated files against the baseline, which
is useful when intentional changes to the output are expected.

Refer to the [Baseline Verification
Guide](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/baseline.md)
for details.

## 3. Workspace organization

The workspace uses a directory structure to separate user-maintained
configuration files from files generated by the pipeline.

All user-maintained configuration files are stored in the **config/**
directory.

The [References Project Configuration
Guide](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/configuration.md)
describes the workspace layout, including the names and purposes of
its directories and files.

## 4. Further reference

The following resources provide additional information about using and
configuring the Lichess Study Indexer.

- [Project README](https://github.com/jomega-github/lichess-study-indexer):
Installation instructions, workspace initialization, and getting started.
- [References Project Configuration
Guide](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/configuration.md):
Workspace organization, configuration files, collections, runs,
filtering rules, and examples.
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
`src/lichess_study_indexer/build/build_verify.py` defines the
pipeline's processing sequence and records the input and output file
dependencies of its steps.
