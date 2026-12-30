# PHI Model benchmark sample: 200 files you can score yourself

[PHI Model](https://phimodel.com) finds and masks patient and clinician details in clinical text. It is under 5 MB and
runs anywhere. We score it on two private benchmarks of our own, and this repository opens 100 files of each: the text,
the gold labels, PHI Model's output, and a small scorer that needs nothing but Python.

| Folder | What it is | Files here | Full benchmark |
|---|---|---:|---:|
| `ipc-1k/` | Clinical notes, letters, forms and reports | 100 | 1,008 |
| `phi-eval-hard/` | Record packets of 11 to 15 short pages, where a model must keep its attention from the first page to the last | 100 | 1,000 |

The people in these files are invented, and so are their numbers and home addresses. Five of the IPC files start from
[example records of a public generator](#five-public-examples), with invented people of ours put in. A few files name real organisations, such as a
bank, only as part of an invented event.

## Results on the full benchmarks

A file is **clean** when no labelled patient, clinician or record identifier is left in it. A **mistake** is an identifier
missed or a clinical term masked.

### IPC 1k

| | Files clean, of 1,008 | Mistakes |
|---|---:|---:|
| **PHI Model** | 1,008 | 182 |
| GPT-6.3 Astra Low | 1,004 | 343 |
| Claude Fable 5.2 | 948 | 7,894 |
| Claude Opus 5.5 | 947 | 8,190 |
| Claude Sonnet 5.5 | 865 | 10,805 |
| Claude Haiku 5.5 | 861 | 9,304 |
| OpenAI privacy filter | 262 | 10,374 |
| Microsoft Presidio | 45 | 20,160 |
| ai4privacy anonymiser | 28 | 12,826 |

Mistakes are counted over 38,462 identifiers and event dates and 28,073 clinical terms. Most of what the language models
miss is in 80 data exports (XML, FHIR, HL7, CSV). GPT-6.3 Astra is scored by our labels of 11 December 2026; by the same
labels PHI Model leaves 1,008 files clean and makes 153 mistakes. [How we measured](https://phimodel.com/#how-we-measured)

### PHI Eval Hard

| | Files clean, of 1,000 | Identifiers missed, of 81,005 | Clinical terms masked |
|---|---:|---:|---:|
| **PHI Model** | 1,000 | 20 | 0 |
| Claude Sonnet 5.6 | 939 | 255 | 180 |
| Claude Haiku 5.5 | 412 | 1,888 | 245 |

**Read this table knowing how the set was made.** We joined short invented pages into packets, kept the packets PHI Model got
fully right, and from those kept the ones where Claude Haiku 5.5 left something readable. So PHI Model's score is high by
construction, and Haiku's is low by construction. Claude Haiku then ran a second time, and that second run is the one in the
table, with the first run's reply for three files whose second one could not be read. Where a Claude model wrote a value with
other capitals or a stray letter, we counted it as found. Claude Sonnet 5.6 played no part in the choice, so its number is the fairest one here. PHI Model's row is the build
customers get. The packets were picked with a newer one, which misses none of the 20, all of them parts of an address. The set shows where long, mixed packets
trip up a language model. It does not estimate how often any tool fails on your own records.

We have not run ChatGPT, Claude Opus or Claude Fable on PHI Eval Hard. If you do, on these 100 files, we would like to hear
about it.

### Somebody else's test

We wrote or assembled both benchmarks above, and we build PHI Model against them. For a set we did not write, see
[NVIDIA's Nemotron-PII](https://huggingface.co/datasets/nvidia/Nemotron-PII) (CC BY 4.0), on its 7,058 health documents:

| | Labels fully hidden | Precision |
|---|---:|---:|
| **PHI Model** | 97.9% | 96.8% |
| Claude Sonnet 5.5 | 92.5% | 98.2% |
| Claude Haiku 5.5 | 93.0% | 97.3% |

Precision here is raw. PHI Model also writes general labels such as `[Facility]`, which NVIDIA's labels do not ask for; if those
are no mistake, its precision is 97.6%.

The set has a third measure, characters hidden, on which the three were close on 17 December 2026: PHI Model 96.1%, Claude
Haiku 5.5 96.0%, Claude Sonnet 5.5 95.7%. Our reading of the labels behind it has changed since, so we do not put a new score of ours
beside those.

Claude's prompt did not ask for visit dates, which Nemotron counts, so its first column is lower than it could be. NVIDIA
does not endorse PHI Model. We have fixed mistakes that we found on this set, so it is not unseen either.

## Results on the 200 files here

`ipc-1k/`, 100 files:

| | Files clean, of 100 | Identifiers missed | Clinical terms and look-alikes masked |
|---|---:|---:|---:|
| **PHI Model** | 100 | 0 of 1,963 | 0 of 1,364 |
| Claude Opus 5.5 | 92 | 65 of 1,963 | 66 of 1,365 |
| Claude Fable 5.2 | 96 | 35 of 1,963 | 81 of 1,365 |
| Claude Haiku 5.5 | 81 | 79 of 1,963 | 81 of 1,365 |
| Claude Sonnet 5.5 | 77 | 86 of 1,963 | 60 of 1,363 |
| OpenAI privacy filter | 28 | 624 of 1,963 | 85 of 1,354 |
| Microsoft Presidio | 7 | 741 of 1,963 | 175 of 1,290 |
| ai4privacy anonymiser | 2 | 1,038 of 1,963 | 89 of 1,249 |

`phi-eval-hard/`, 100 files:

| | Files clean, of 100 | Identifiers missed | Clinical terms and look-alikes masked |
|---|---:|---:|---:|
| **PHI Model** | 100 | 0 of 6,665 | 0 of 3,699 |
| Claude Sonnet 5.6 | 96 | 15 of 6,665 | 14 of 3,699 |
| Claude Haiku 5.5 | 35 | 182 of 6,665 | 22 of 3,699 |

**Do not read the first of these tables as a rate.** We picked its 100 files because PHI Model gets them right and Claude Opus 5.5
does worse. In 10 of them Opus misses an identifier, and in 27 more it masks a clinical term. In the other 63 it makes
neither mistake; it hides more harmless words than PHI Model does. 50 of the 65 identifiers Opus misses are in the five public
examples. The fair comparison is the full benchmark above, where Opus leaves 947 of 1,008 files clean. GPT-6.3 Astra has no row
here because only its totals were saved.

The 100 packets of PHI Eval Hard were drawn without looking at any score, so their table is a fair sample of that set.

## How the 200 were picked

**IPC 1k, by result.** We kept the files where PHI Model misses no identifier and masks no clinical term, and where Claude Opus 5.5
misses one, masks one or hides more harmless words. We ranked them in that order and took the first 100 that pass the
checks below. The point is to show where a strong language model slips, on files you can open.

**PHI Eval Hard, by lot.** We sorted the packets by a hash of the file name and went down the list. No score was used here, though
the full set was itself chosen by result, as described above.

A file of either set is here only if:

- it holds no real medical record, and nothing copied from one. Many pages follow the layout of real forms, letters and
  reports, because that is what a tool meets at work;
- its phone numbers, web addresses and email domains are in ranges reserved for fiction, or plainly invented (one clinic
  line is a 555 number outside the reserved block);
- no provider number, health card, national ID, tax number or card number in it passes the checksum of its kind, in the 25 or
  so national schemes we test, unless `SYN-` marks it as invented;
- no patient's or client's home in it stands on a street in one of 86 large cities with a one-word name, by the
  labels. Homes in other places, Kansas City among them, were only read by eye. All home addresses are
  invented either way;
- it was then read in full, and nothing in it could be mistaken for a real person or a real home. When in doubt, we dropped
  it.

At first we also passed over files modelled on one particular public form. That rule is gone, but we did not redraw PHI Eval Hard,
so those pages are thinner here than in the full set.

This repository opened on 11 December 2026 with ten files, picked as the hardest for five open tools. Four of them are still
here. The other six are in the [first version](https://github.com/PHI-Mask/phimodel-benchmark-sample/tree/aff3f4b).

In the full PHI Eval Hard a page can stand in up to 13 packets, and here in up to 4.

## Run the scorer

```
python3 scorer/score.py
```

That scores PHI Model's output on both sets and prints every miss. To score another tool, write one JSON line per file:

```
{"file": "files/hard-0005.txt", "spans": [[154, 168, "person-name"], [201, 211]]}
```

```
python3 scorer/score.py phi-eval-hard my-tool.spans.jsonl
python3 scorer/score.py ipc-1k my-tool.spans.jsonl
```

A span means "these characters are hidden". Offsets count Unicode code points. The label is optional; with it, the scorer can
apply the rules on dates and coded values. A file with no line counts as nothing hidden. On these 200 files the script gives
the same counts as our full scorer, for PHI Model and for every other tool above.

## What is in each folder

| Path | What it is |
|---|---|
| `files/<entry>.txt` | The file, byte for byte as in the benchmark |
| `labels/<entry>.json` | Its gold labels, with the IPC reading applied |
| `phimodel-output/<entry>.txt` | PHI Model's masked text, IPC Ontario setting, build of 28 December 2026 |
| `phimodel-output/spans.jsonl` | The same output as character spans, which the scorer reads |

A label file holds:

- `targets`: every labelled value with its place (`start`, `end`), its class (`cls`), whose it is (`subject`,
  `professional`) and its `row`: `direct` (a patient's or relative's identifier), `clin` (a clinician's), `fac` (a care
  facility), `ind` (another indirect identifier), `keep` (must stay readable) or `skip` (not scored). `scored` lists the
  characters that count. For a facility, `distinctive` lists the words that must go for it to count as generalised.
- `knownNegatives`: look-alikes that must stay readable, such as clinical terms, field labels and codes.
- `recordIds`, `mayHide`, `joinedWords`: record IDs found by structure, and what a tool may hide without a mistake.
- `sha256` of the file.

## The guidance the labels follow

The labels read the Ontario Information and Privacy Commissioner's De-Identification Guidelines (October 2025) and PHIPA the
same way for every tool:

- **Patients' and relatives' direct identifiers go**: names, health card and chart numbers, addresses, phones, emails, IDs.
- **Clinicians' names and contact details go.** Under PHIPA s.4(1)(b), who cared for a patient is part of the patient's
  information.
- **Care facilities go, or are generalised** ("Lakeview Orthopedic Clinic" to "[...] Orthopedic Clinic").
- **Other indirect identifiers are handled**: towns, schools, birth dates, postal codes, ages of 90 and over. Provinces,
  states and countries stay.
- **Clinical content stays readable**: diagnoses, medications, results, amounts, and organisations that identify no patient.
- Visit dates, times of day and sex are not scored here.

A value counts as missed if any of its scored letters or digits is readable.

## Five public examples

Five files of `ipc-1k/`, whose names end in `payer-transitions`, start from output of
[Synthea](https://github.com/synthetichealth/synthea), the synthetic patient generator of The MITRE Corporation
([Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)). We put our own invented people and numbers into them. Their text stays
under that licence; the labels beside it are ours. MITRE does not endorse PHI Model.

## Licence

© 2026 PHI Mask, Inc. Apart from the text of the five public examples, the files, labels and PHI Model output are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the scorer under the MIT licence. See [LICENSE](LICENSE).

Please do not train a model on these files and then report a score on them.
