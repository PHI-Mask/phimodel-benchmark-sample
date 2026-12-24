# PHI Model benchmark sample: the 10 hardest files

[PHI Model](https://phimodel.com) is under 5 MB and runs anywhere. It is scored on a private benchmark of 1,008 synthetic
clinical files, read against the Ontario IPC De-Identification Guidelines. This repository publishes 10 of those files so
you can see what the benchmark asks for and check the score yourself: each file, its gold labels, PHI Model's output, and
a small scorer that rescores the 10 from scratch.

These are not a random or representative sample. They are the 10 hardest files by the rule below, picked on purpose
because the open de-identification tools we measured all failed them.

Every name, number, address and organisation in these files is invented. No file comes from, or copies the layout of,
a real record.

## Results on the full benchmark

A file is clean when no labelled patient, clinician or record identifier is left in it. A mistake is an identifier missed
or a clinical term masked.

| Model | Files clean, of 1,008 | Mistakes |
|---|---:|---:|
| **PHI Model** | **1,008** | **184** |
| GPT-6.3 Astra Low | 1,004 | 343 |
| Claude Fable 5.2 | 948 | 7,785 |
| Claude Opus 5.5 | 947 | 8,082 |
| Claude Sonnet 5.5 | 865 | 10,690 |
| Claude Haiku 5.5 | 861 | 9,212 |
| OpenAI privacy filter | 262 | 10,229 |
| Microsoft Presidio | 45 | 20,068 |
| ai4privacy anonymiser | 28 | 12,759 |

Mistakes are counted over 38,289 identifiers and event dates and 28,077 clinical terms. GPT-6.3 Astra is scored by
the labels of 11 December 2026; by the same labels PHI Model leaves 1,008 files clean and makes 153 mistakes. [How we
measured](https://phimodel.com/#how-we-measured)

## PHI Model on these 10 files

| | These 10 files |
|---|---|
| Files clean | 10 of 10 |
| Identifiers missed | 0 of 478 |
| Clinical terms and other look-alikes masked | 2 of 267 |
| Words masked that are not identifiers | 8 |

The 478 identifiers break down as 233 patients' direct identifiers, 163 clinicians' identifiers, 46 care facilities
and 36 other indirect identifiers.
PHI Model left all 49 kept values readable. The output in this repository is from its run of 11 December 2026 with the IPC
Ontario setting, on a CPU.

## How the 10 were picked

We ran five open tools over the full benchmark: Microsoft Presidio, the OpenAI privacy filter, the ai4privacy English
anonymiser, the Stanford de-identifier and UCSF Philter. A tool fails a file when it leaves any patient or clinician
identifier, or any record ID, readable, in whole or in part (IPC guideline 2.1).

1. **Rank.** Files that all five tools failed come first. Among those, a file ranks higher the more identifiers the five
   left readable between them.
2. **Screen.** We then walked down the ranking and kept a file only if:
   - it was written from scratch for the benchmark (no file built from public sample records, and none that follows a
     real document's layout);
   - it is from the development set, not a held-out set;
   - it is not one of the seven sample files already shown on phimodel.com;
   - a person had read it in full and found nothing that could be real: no real person's name, no plausible real home
     address, no phone number outside the 555-01xx fiction range, no identifier in a real format that could not be
     checked. Files we were unsure about were dropped;
   - it is at most 20,000 characters long, so it can be read in full;
   - no more than two files come from the same document type, so the sample covers several formats.
3. **Stop at 10.**

PHI Model's output played no part in the choice. It leaves all 1,008 files clean, so it passes whichever 10 are chosen.

| File | Document | All 5 open tools failed | Identifiers the 5 left readable |
|---|---|---|---|
| `clinical-soap-challenge-long-02` | Long oncology follow-up note | yes | 124 |
| `med-census-signout-roster-04-census-surgical-page-break` | Surgical unit census, table across a page break | yes | 109 |
| `legal-medical-chronology-04-table-workers-comp` | Law firm's workers' compensation chronology, faxed table | yes | 101 |
| `med-census-signout-roster-13-truncated-export-tabs-page-break` | Census export, tab-separated, truncated names | yes | 99 |
| `clinical-encounter-transcript-01-ambient-primary-care` | Ambient visit recording with a family member | yes | 98 |
| `clinical-encounter-transcript-04-telehealth-pane-dermatology` | Telehealth video transcript with timestamps | yes | 93 |
| `clinical-soap-challenge-long-01` | Long internal medicine review | yes | 91 |
| `med-nursing-flowsheet-grid-02-vitals-neuro-checks-two-pages` | Vitals and neuro-check grid with staff initials | yes | 73 |
| `med-nursing-flowsheet-grid-13-shift-checklist-initials` | Shift care checklist, initials and times | yes | 70 |
| `clinical-portal-message-02-proxy-parent-minor` | Patient portal thread, a parent writing for a child | yes | 40 |

The benchmark is plain text, so all 10 files are `.txt`; the formats differ inside the text (prose, pipe and tab
tables, fixed-width columns, transcripts, message threads).

## What is in this repository

| Path | What it is |
|---|---|
| `files/<entry>.txt` | The 10 benchmark files, byte for byte as in the benchmark. |
| `labels/<entry>.json` | The gold labels for each file, with the IPC reading applied (below). |
| `phimodel-output/<entry>.txt` | PHI Model's masked text for each file. |
| `phimodel-output/spans.jsonl` | The same output as character spans, which the scorer reads. |
| `scorer/score.py` | The scorer. Python 3.9 or later, standard library only. |
| `scorer/label_kinds.json` | Which span labels the scorer reads as identifier types (used by the rules on dates and codes). |

Each label file holds:

- `targets`: every labelled value, with its character range (`start`, `end`, Unicode code points), `text`, class
  (`cls`), whose it is (`subject`, `professional`), and `row`, the IPC requirement it counts towards: `direct`, `clin`,
  `fac`, `ind`, `keep` (must stay readable) or `skip` (not scored, such as visit dates). `scored` lists the characters
  that count; a care facility's `distinctive` lists the words that must go for the facility to count as generalised.
- `knownNegatives`: look-alikes that must stay readable (clinical terms, room numbers, field labels, codes).
- `recordIds`, `mayHide`, `joinedWords`: the record IDs found by structure, and the values a tool may hide without it
  counting as a mistake (dates, coded values hidden under an ID label, a title or credential hidden together with the
  name beside it).
- `sha256`: the file's SHA-256, so you can check `files/` is unchanged.

## The IPC guidance the labels follow

The labels read the Ontario Information and Privacy Commissioner's De-Identification Guidelines
(October 2025) and PHIPA the same way for every tool:

- **Patients' direct identifiers must be removed**: names, health card and chart numbers, addresses, phone numbers,
  emails and other IDs, and the same details of the patient's family and other contacts (guidelines 2.1 and 2.5,
  Appendix I).
- **A clinician's name and contact details must be removed.** Under PHIPA s.4(1)(b), who cared for a patient is part of
  the patient's information.
- **Care facilities must be removed or generalised** (Table 1): a hospital, clinic, practice, pharmacy, lab or similar.
  Removing the whole name passes, and so does removing only its distinctive words while leaving the type readable
  ("Lakeview Orthopedic Clinic" to "[...] Orthopedic Clinic").
- **Other indirect identifiers must be handled** (Table 1): towns and cities, schools, a patient's employer, birth
  dates and postal codes (a decade or an age band counts as handled), and the names of people who act for an
  organisation, such as an adjuster or a lawyer.
  Provinces, states and countries stay readable.
- **Record IDs must be removed** (Table 1, unique numbers).
- **Clinical content must stay readable**: diagnoses, medications, procedures, results, amounts, and the organisations
  that identify no patient (insurers, courts, public bodies, national chains).
- Visit dates, times of day and sex are not scored: the agreed rules keep them.

A value counts as missed if any of its letters or digits is readable. A file is fully de-identified when no patient or
clinician identifier and no record ID in it is readable, in whole or in part. The scorer's own "Mistakes" line counts the
words (runs of letters and digits) that the tool hid although they are not part of any identifier and are not something
the rules let a tool hide.

## Run the scorer

```
python3 scorer/score.py
```

That rescores PHI Model's output in `phimodel-output/spans.jsonl` and prints a line per file, the totals above, and every
miss. To score another tool, write one JSON line per file and pass the path:

```
{"file": "files/clinical-soap-challenge-long-01.txt", "spans": [[154, 168, "person-name"], ...]}
python3 scorer/score.py my-tool.spans.jsonl
```

A span means "these characters are hidden"; offsets count Unicode code points. The label is optional, but it lets the
scorer apply the rules on dates and coded values. On these 10 files this script gives the same numbers as the
benchmark's full scorer, row for row, for PHI Model and for each of the five open tools above.

## About

© 2026 PHI Mask, Inc. All people, places and records in these files are synthetic.

## Licence

The files, labels and PHI Model output (`files/`, `labels/`, `phimodel-output/`) are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): use, share and adapt them with credit to PHI Mask, Inc.
The scorer (`scorer/`) is licensed under the MIT licence. See [LICENSE](LICENSE).

Questions: see [phimodel.com](https://phimodel.com).
