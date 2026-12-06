# Importing study_info_concepts.json into Excel

This document explains how to load `study_info_concepts.json` into
Microsoft Excel using Power Query so that the data can be filtered,
searched, sorted, and analyzed without writing additional scripts.

## Import JSON

1. Open Excel.
2. Select the **Data** tab.
3. Select **Get Data** -> **From File** -> **From JSON**.
4. Select `ir/study_info_concepts.json`.

Excel opens the Power Query Editor.

## Convert the Top-Level Structure

The JSON file contains a top-level object with a `studies` field.

You should see something similar to:

| Name | Value |
|--------|--------|
| studies | List |

1. Right-click the `List` value.
2. Select **Drill Down**.

The view should now display a list of records.

## Convert the Studies List to a Table

You should see:

```text
List
Record
Record
Record
...
```

1. Select **To Table**.
2. Accept the default options.
3. Click **OK**.

You should now have:

| Column1 |
|----------|
| Record |
| Record |
| Record |

## Expand Study Fields

1. Click the expand icon in the `Column1` header.
2. Select the desired study-level fields.
3. Click **OK**.

You now have one row per study.

Typical study-level fields include:

- study_name
- study_id
- owner
- is_public
- is_annotated_study
- chapters

## Expand Chapters

The `chapters` column contains a List.

To create one row per chapter:

1. Click the expand icon on the `chapters` column.
2. Select **Expand to New Rows**.

The table now contains one row per chapter.

The study information is automatically duplicated onto every chapter row.

## Expand Chapter Fields

After expanding chapters, the `chapters` column contains Records.

1. Click the expand icon on the `chapters` column.
2. Select the desired chapter fields.
3. Click **OK**.

Typical chapter-level fields include:

- chapter_name
- chapter_type
- concepts
- alias_hits
- nonoccurring_pgn_tags

## Expanding Lists

Many chapter fields are stored as Lists.

Examples:

- concepts
- alias_hits
- nonoccurring_pgn_tags

There are two common ways to expand Lists.

### Expand to New Rows

Creates one row for each item.

Example:

```text
[ECO, Event, Site]
```

becomes:

| tag |
|------|
| ECO |
| Event |
| Site |

This format is best for filtering, counting, pivot tables, and analysis.

### Extract Values

Joins all items into a single cell.

Example:

```text
[ECO, Event, Site]
```

becomes:

```text
ECO, Event, Site
```

This format is best for reading but less useful for analysis.

## Create a Pivot Table

1. Select the imported table.
2. Select **Insert** -> **PivotTable**.
3. Click **OK**.

Examples:

### Annotated vs Unannotated Studies

Rows:
- is_annotated_study

Values:
- Count of study_name

### Studies by Owner

Rows:
- owner

Values:
- Count of study_name

### Chapters by Type

Rows:
- chapter_type

Values:
- Count of chapter_name

### Missing PGN Tags

Rows:
- nonoccurring_pgn_tags

Values:
- Count of nonoccurring_pgn_tags

## Useful Rules

- **List -> Expand to New Rows**
- **Record -> Expand to Columns**
- **Drill Down -> Focus on one object**
- **Expand -> Keep parent data and add child data**

For most analysis tasks, prefer **Expand** over **Drill Down** because it preserves context from the parent study and chapter records.
