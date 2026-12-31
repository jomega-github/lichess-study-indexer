# Baseline Verification Guide

## 1. Purpose

The Lichess Study Indexer provides baseline verification to help users
detect unexpected changes in generated reports and metrics.

A **baseline** is an approved snapshot of the pipeline's published
outputs. After the pipeline completes, **build_verify** compares the
current reports and metrics against this snapshot and identifies any
differences.

Differences may result from intentional changes to configuration,
updates to study content, changes in the indexing software, or
processing errors. Baseline verification does not determine whether a
change is correct. It alerts the user so the results can be reviewed
before publication.

The baseline is updated explicitly using the **update_baseline** command
after the user has reviewed and accepted the generated results.

## 2. Baseline Structure

The baseline is stored in a single `baseline/` directory at the root
of the user's workspace. It contains approved copies of generated
reports and metrics, preserving their relative paths within the
workspace.

For example:

```text
workspace/
    output/
        glossary.md
    runs/
        Public/
            output/
                toc.md
            metrics/
                concept_metrics.md
    baseline/
        output/
            glossary.md
        runs/
            Public/
                output/
                    toc.md
                metrics/
                    concept_metrics.md
```

The baseline includes:

- Corpus-wide files from `output/` and `metrics/`.
- Run-specific files from `runs/<run>/output/` and
  `runs/<run>/metrics/`.

Configuration files (`config/`), retrieved source data (`input/`),
and intermediate representations (`ir/`) are not included in the
baseline.

The `baseline/` directory is created by the `update_baseline` command
when the user approves the generated results for the first time.
Subsequent updates synchronize the baseline with the current
published files, including removing baseline files whose
corresponding generated files no longer exist.

The baseline is independent of the pipeline's configuration and
processing data. Its purpose is to preserve an approved snapshot
of the reports and metrics that users may choose to publish.

## 3. Baseline Verification

When `build_verify` runs, it first completes the pipeline's corpus
processing and all enabled runs. After processing finishes, it compares
the generated reports and metrics against the approved baseline.

The comparison examines files in both the workspace's published output
directories and the corresponding directories under `baseline/`.

Each file is classified using one of four statuses:

| Status | Meaning |
| --- | --- |
| MATCH | The generated file and baseline file have identical contents. |
| CHANGED | Both files exist, but their contents differ. |
| NEW | A generated file exists without a corresponding baseline file. |
| MISSING | A baseline file exists without a corresponding generated file. |

The comparison uses file contents rather than relying on file sizes
or modification timestamps.

### Verification results

Baseline differences do not interrupt pipeline processing. Instead,
all differences are collected and reported together after the pipeline
has completed.

For example:

```text
    Baseline verification
    =====================
    CHANGED  runs/Public/output/toc.md
    NEW      runs/Public/metrics/study_metrics.md
    MISSING  runs/Advanced/output/player_index.md

    Baseline differences: 3
    BASELINE VERIFICATION FAILED
```

If any differences are found, `build_verify` exits with a nonzero
status. This does not necessarily mean the generated results are
incorrect. Differences may be intentional, but they should be
reviewed before updating the baseline.

If all files match, verification succeeds.

### Optional verification

If the `baseline/` directory does not exist, `build_verify` skips
baseline comparison.

Users can also explicitly disable baseline comparison by running:

    build_verify --no-verify

This is useful when making intentional changes that are expected
to affect many reports.

The `--no-verify` option does not disable configuration validation,
pipeline processing, or checks that required generated files exist.
It skips only the final comparison against the baseline.

## 4. Updating the Baseline

When baseline verification reports differences, the user should
review the generated reports and metrics to determine whether the
changes are expected and acceptable.

The Lichess Study Indexer does not automatically approve differences.
The baseline is updated only when the user explicitly runs:

```text
update_baseline
```

The command identifies the current published files and displays
their corresponding locations under `baseline/`.

Before making changes, it asks for confirmation. The user must
answer `yes` to proceed. Any other response cancels the operation.

### What updating does

When confirmed, `update_baseline`:

1. Copies the current corpus-wide and run-specific reports and
   metrics into the corresponding locations under `baseline/`.
2. Replaces existing baseline files with the current generated
   versions.
3. Removes baseline files whose corresponding generated files
   no longer exist.
4. Leaves configuration, source data, intermediate files, and
   generated reports unchanged.

If `baseline/` does not yet exist, the command creates it.

### Recommended workflow

When making an intentional change that affects generated reports:

1. Run `build_verify --no-verify` to complete the pipeline without
   stopping because of baseline differences.
2. Review the generated reports and metrics using a comparison
   tool of your choice.
3. Run `update_baseline` and confirm the update when satisfied.
4. Run `build_verify` normally to confirm that all published files
   match the updated baseline.

Updating the baseline means accepting the current generated results
as the new reference. It does not independently establish that
those results are correct.

## 5. Output Validation vs. Baseline Verification

The pipeline performs two different kinds of checks:

- **Output validation** checks that processing steps produced the
  expected files and did not leave behind files that should have
  been skipped.
- **Baseline verification** compares the current published reports
  and metrics against the approved baseline.

These checks serve different purposes and are performed at
different stages.

### Output validation

During pipeline execution, `build_verify` checks that required
generated files exist.

Some reports are conditional. For example, the Player Index and
Opening Index are generated only when a run contains eligible
games.

When a report is intentionally skipped, its generator records that
status. The pipeline then checks that no stale copy of the skipped
report remains in the output directory.

A stale file is an error because it could be mistaken for a report
generated by the current run.

Output validation is always performed, including when the
`--no-verify` option is used.

### Baseline verification

After the pipeline completes, baseline verification compares the
current published files with the approved baseline.

A report that existed in the baseline but is no longer generated
is reported as `MISSING`.

This may be intentional. For example, a change to a run's filters
might leave it with no eligible games for the Player Index.

The missing report is not necessarily a processing error, but
the change should be reviewed before updating the baseline.

### Example

Suppose a run previously generated `player_index.md`, but a
configuration change causes the report to be skipped.

Two situations must be distinguished:

1. **The report is skipped and its output file is absent.**
   Output validation succeeds. If the report exists in the
   baseline, baseline verification reports `MISSING`.

2. **The report is skipped but an old output file remains.**
   Output validation fails because the file should not exist.
   This error is detected regardless of whether the file
   matches the baseline.

The distinction ensures that the pipeline does not publish stale
reports while still allowing intentional changes to the set of
generated reports.

Baseline verification detects changes that require review.
Output validation detects inconsistencies in the current
pipeline results.

### Handling Stale Reports

When a configuration change causes a previously generated report
to be skipped, the report file from an earlier execution may still
exist in the workspace.

The pipeline does not automatically delete such files. It cannot
determine whether the change was intentional or resulted from a
configuration mistake.

If a report is marked as skipped but its output file still exists,
`build_verify` stops with an error identifying the unexpected file.

The user should review the configuration and determine whether the
report should still be generated. If skipping the report is correct,
the user must manually remove the stale output file and rerun
`build_verify`.

Once the stale file has been removed, output validation can succeed.
Baseline verification will then report the file as `MISSING` if it
exists in the approved baseline. The user can review and accept
that difference using `update_baseline`.

## 6. Further reference

The following resources provide additional information about using and
configuring the Lichess Study Indexer.

- [Project README](https://github.com/jomega-github/lichess-study-indexer):
Installation instructions, workspace initialization, and getting started.
- [References Project Configuration
Guide](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/configuration.md):
Workspace organization, configuration files, collections, runs,
filtering rules, and examples.
- [Understanding the Lichess Study Indexer Pipeline](https://github.com/jomega-github/lichess-study-indexer/blob/main/docs/pipeline.md): A high-level overview of how the Lichess Study
Indexer processes studies and produces indexes, reports, and
metrics.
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
