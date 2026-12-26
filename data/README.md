# Archived datasets

These files accompany the [SeedClass case study](../README.md#training-dataset)
of Enhanced Metafile (EMF) inputs to Windows GDI on a legacy Windows system.
The ZIP archives were first added in commit `afcd6e7fef50`. This inventory
describes the archives distributed with this README. The original study
snapshot is available at commit `623398ce41c5`. Commit dates record additions
to the repository. Collection dates cannot be inferred from them.

An **entry** is a file at any depth in a ZIP archive. Counts exclude directory
records. **Distinct files** are counted by the SHA-256 digest of their
uncompressed bytes, regardless of filename or path. Two files that render
the same image can still have different bytes.

## Training datasets

The [notebook](../notebooks/SeedClass.ipynb) assigns label `0` to entries from
`valid.zip` and label `1` to entries from `crash.zip`. These labels record
which samples the study classified as valid or associated with a crash.
They do not certify EMF conformance or guarantee the same behavior on other
systems.

| Collection | `valid.zip` | `crash.zip` | Total entries | Share labeled 1 | Distinct files |
| --- | ---: | ---: | ---: | ---: | ---: |
| [`training/balanced/`](training/balanced/) | 2,605 | 1,702 | 4,307 | 39.52% | 4,307 |
| [`training/imbalanced/`](training/imbalanced/) | 23,244 | 4,613 | 27,857 | 16.56% | 27,857 |
| [`training/large/`](training/large/) | 959 | 17 | 976 | 1.74% | 976 |

The [notebook configuration](../notebooks/config.py) selects either `balanced/`
or `imbalanced/`. The share labeled `1` is the number of `crash.zip` entries
divided by total entries in that row. Even in `balanced/`, the two classes
have unequal counts.

Across the six training archives, **33,140 entries represent
28,833 distinct files**. Every entry in `balanced/` also appears under
the same label in `imbalanced/`. The 976 files in `large/` are distinct and
have no exact matches in either collection.

## Sample collections

| Archive | Entries | Distinct files | Relationship to other records |
| --- | ---: | ---: | --- |
| `samples/original.zip` | 421 | 421 | Original collection in [`samples/`](samples/). |
| `samples/discarded.zip` | 272 | 272 | All 272 files also occur in `samples/original.zip`. |
| `samples/splitted.zip` | 24,264 | 24,222 | 42 files occur twice each. |
| `fuzzing/original.zip` | 1,000 | 1,000 | The notebook's `ORIGINAL_ARCHIVE`. |

The two archives named `original.zip` share one byte-identical file.
Of the 1,000 files in `fuzzing/original.zip`, 769 also occur in
`samples/splitted.zip`.

The notebook loads `fuzzing/original.zip` without an explicit label, so
[`load_data`](../notebooks/utils.py) assigns its default value of `0`.
That value provides no independent evidence of validity.

## Evaluation records

The figures and evaluation results in the main README describe the original
study. They have not been regenerated using the current training archives.

The [evaluation table](../README.md#evaluation-results) uses the following
names for the five result sets in [`fuzzing/`](fuzzing/).

| Evaluation row | Directory under `fuzzing/` | `output.zip` entries | `sorted/all.zip` entries |
| --- | --- | ---: | ---: |
| Randomize | `randomized/` | 154 | 90 |
| Minimize | `minimized/` | 145 | 84 |
| Predict (balanced) | `predicted/balanced/` | 4,245 | 4,181 |
| Predict (imbalanced) | `predicted/imbalanced/` | 3,543 | 3,469 |
| Combine | `combined/` | 2,675 | 2,642 |

`output.zip` counts include all file types. Every file in `sorted/all.zip`
has an `.emf` extension. Neither column measures unique crashes or bugs.
The [`bugs/`](bugs/) directory contains 68 EMF samples and 54 HTML reports.
Do not assume a one-to-one correspondence between samples and reports.

The seven pairs of `CrashSort.log` and `CrashDistribute.log` files under
`training/` and `fuzzing/` are archived records. New script logs go to
`outputs/logs/` at the repository root.

## Reporting dataset use

Record the repository commit and full archive paths, especially for files
named `original.zip`. Identify the archive versions and state whether
totals count entries or distinct files.
