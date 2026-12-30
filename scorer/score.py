#!/usr/bin/env python3
"""Rescore a tool's output on the sample files against the Ontario IPC reading of the labels.

Usage:
    python3 scorer/score.py                          both sets, PHI Model's output
    python3 scorer/score.py ipc-1k [SPANS_JSONL]
    python3 scorer/score.py phi-eval-hard [SPANS_JSONL]

SPANS_JSONL holds one line per file: {"file": "files/<entry>.txt", "spans": [[start, end, "label"], ...]}.
A span means "these characters are hidden". Offsets count Unicode code points. With no SPANS_JSONL the script
scores PHI Model's output, <set>/phimodel-output/spans.jsonl. Python 3.9 or later, standard library only.

The IPC reading (which label is a direct identifier, a clinician's identifier, a care facility and so on) is
already written into each <set>/labels/<entry>.json file, so this script only applies it. See README.md.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = json.loads((ROOT / "scorer" / "label_kinds.json").read_text(encoding="utf-8"))
SETS = ["ipc-1k", "phi-eval-hard"]
UNTYPED = set(KINDS["untyped"])
ID_LABELS = set(KINDS["id"])
ROWS = [
    ("direct", "Patients' direct identifiers removed (IPC 2.5, Appendix I)"),
    ("clin", "Clinicians' identifiers removed (PHIPA s.4(1)(b))"),
    ("fac", "Care facilities removed or generalised (IPC Table 1)"),
    ("ind", "Other indirect identifiers handled (IPC Table 1)"),
    ("rec", "Record IDs removed (IPC Table 1)"),
]


def label_kind(label):
    """'id', 'date', 'untyped' or 'other' for a tool's span label ('class' or 'class/owner')."""
    base = (label or "").split("/")[0].lower()
    if base in UNTYPED:
        return "untyped"
    if base in ID_LABELS:
        return "id"
    if "date" in base or "time" in base or base == "dob":
        return "date"
    return "other"


def chars(ranges):
    return [i for a, b in ranges for i in range(a, b)]


def score_file(lab, src, spans):
    n = len(src)
    cover = bytearray(n + 1)
    for s in spans:
        for i in range(max(0, s[0]), min(n, s[1])):
            cover[i] = 1
    idc, quiet = bytearray(n + 1), bytearray(n + 1)
    c = {}
    add = lambda k, v=1: c.__setitem__(k, c.get(k, 0) + v)
    leak = clin_shown = rec_shown = False
    misses = []

    for t in lab["targets"]:
        row = t["row"]
        if row == "skip":
            for i in range(t["start"], t["end"]):
                quiet[i] = 1
            continue
        region = set(chars(t.get("regionParts", [])))
        for i in region:
            quiet[i] = 1
        if row != "keep":
            for i in range(t["start"], t["end"]):
                if i not in region:
                    idc[i] = 1
        idx = chars(t["scored"])
        shown = sum(1 for i in idx if not cover[i])
        if row == "keep":
            add("keep_n")
            if any(cover[i] for i in idx):
                add("keep_hidden")
                misses.append(("kept value hidden", t))
            continue
        add(row + "_n")
        if shown == 0:
            continue
        if row == "fac" and shown < len(idx) and t.get("distinctive") and not any(
                not cover[i] for i in chars(t["distinctive"]) if src[i].isalnum()):
            continue  # generalised: every distinctive word hidden, the facility type left readable
        add(row + "_missed")
        misses.append(("readable" if shown == len(idx) else "partly readable", t))
        if row == "direct":
            leak = True
        if row == "clin":
            clin_shown = True

    for ng in lab["knownNegatives"]:
        if ng["row"] == "skip":
            for i in range(ng["start"], ng["end"]):
                quiet[i] = 1
            continue
        if ng["row"] == "neg-code":
            over = [label_kind(s[2] if len(s) > 2 else None) for s in spans if s[0] < ng["end"] and s[1] > ng["start"]]
            if over and all(k in ("id", "untyped") for k in over):
                for i in range(ng["start"], ng["end"]):
                    quiet[i] = 1
                continue
        add("neg_n")
        if any(cover[i] for i in range(ng["start"], ng["end"]) if src[i].isalnum()):
            add("neg_hidden")
            misses.append(("non-identifier hidden", ng))

    for r in lab["recordIds"]:
        if not r["overlapsIdentifier"]:
            for i in range(r["start"], r["end"]):
                quiet[i] = 1
        if r["labelled"]:
            continue
        add("rec_n")
        if any(not cover[i] for i in range(r["start"], r["end"]) if src[i].isalnum()):
            add("rec_missed")
            rec_shown = True
            misses.append(("record ID readable", r))

    # The day of a visit, a clock time and an appointment slot: hiding one is neither a hit nor a mistake.
    for i in chars(lab["mayHide"]["visits"]):
        quiet[i] = 1
    # A file name that holds an identifier may be hidden whole.
    for a, b in lab["mayHide"]["attachments"]:
        if all(cover[i] for i in range(a, b) if src[i].isalnum()):
            for i in range(a, b):
                quiet[i] = 1

    dates, codes = set(chars(lab["mayHide"]["dates"])), set(chars(lab["mayHide"]["codes"]))
    for s in spans:
        kind = label_kind(s[2] if len(s) > 2 else None)
        for i in range(max(0, s[0]), min(n, s[1])):
            if not idc[i] and ((i in dates and kind != "id") or (i in codes and kind in ("id", "untyped"))):
                quiet[i] = 1

    def one_span(a, b, c0, d0):
        return any(s[0] <= a and s[1] >= b and s[0] < d0 and s[1] > c0 for s in spans)

    for h in lab["joinedWords"]["honour"]:
        a, b = h["word"]
        if cover[a] and cover[b - 1] and one_span(a, b, *h["target"]):
            for i in range(a, b):
                quiet[i] = 1
    for j in lab["joinedWords"]["connectors"]:
        a, b = j["word"]
        l, r = j["left"], j["right"]
        if not (cover[a] and cover[b - 1]) or (not j["rightIsTarget"] and not cover[r]):
            continue
        if one_span(l - 1, r + 1, a, b):
            for i in range(a, b):
                quiet[i] = 1

    # Words hidden by mistake: a run of letters and digits that is hidden, touches no identifier, and is not a
    # value the rules let a tool hide (dates, coded values under an ID label, titles joined to a name).
    i = 0
    while i < n:
        if not src[i].isalnum():
            i += 1
            continue
        j = i
        while j < n and src[j].isalnum():
            j += 1
        w = range(i, j)
        if not any(idc[k] for k in w) and any(cover[k] for k in w) and not any(quiet[k] for k in w):
            add("extra_words")
        i = j
    c["clear"] = 0 if (leak or clin_shown or rec_shown) else 1
    return c, misses


def score_set(name, path):
    home = ROOT / name
    preds = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            j = json.loads(line)
            preds[Path(j["file"]).stem] = j["spans"]
    total, per = {}, []
    for lp in sorted((home / "labels").glob("*.json")):
        lab = json.loads(lp.read_text(encoding="utf-8"))
        # newline="" keeps the file's own line ends, which the offsets count
        with open(home / lab["file"], encoding="utf-8", newline="") as f:
            src = f.read()
        if lab["entry"] not in preds:
            print(f"missing output for {lab['entry']}: scored as nothing hidden", file=sys.stderr)
        c, misses = score_file(lab, src, preds.get(lab["entry"], []))
        for k, v in c.items():
            total[k] = total.get(k, 0) + v
        per.append((lab["entry"], c, misses))

    g = lambda k: total.get(k, 0)
    of = sum(g(k + "_n") for k, _ in ROWS)
    found = of - sum(g(k + "_missed") for k, _ in ROWS)
    print(f"{name}: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}, {len(per)} files\n")
    print(f"Files clean (IPC 2.1): {g('clear')} of {len(per)}")
    print(f"Identifiers removed: {100 * found / max(1, of):.1f}% ({found} of {of})")
    for k, label in ROWS:
        print(f"  {label}: {g(k + '_n') - g(k + '_missed')} of {g(k + '_n')}")
    print(f"Words hidden that are not identifiers: {g('extra_words')}")
    print(f"Clinical terms and other look-alikes left readable: {g('neg_n') - g('neg_hidden')} of {g('neg_n')}")
    print(f"Kept values left readable: {g('keep_n') - g('keep_hidden')} of {g('keep_n')}")
    shown = [(e, m) for e, _, ms in per for m in ms]
    if shown:
        print("\nMisses:")
        for entry, (what, t) in shown:
            print(f"  {entry} [{t['start']}, {t['end']}) {t.get('cls') or t.get('reason') or 'record ID'}: {what}")
    print()


def main(argv):
    names = [argv[0]] if argv else SETS
    if names[0] not in SETS:
        sys.exit(f"the first argument is a set: {' or '.join(SETS)}")
    for name in names:
        score_set(name, Path(argv[1]) if len(argv) > 1 else ROOT / name / "phimodel-output" / "spans.jsonl")


if __name__ == "__main__":
    main(sys.argv[1:])
