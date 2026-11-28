from pathlib import Path

path = Path("docs/case_study.md")
text = path.read_text(encoding="utf-8")

old_rel = (
    "- **Judge reliability:** the judge agreed with my human labels on 22 of 24 cases "
    "(91.7%, 95% CI 74.2% to 97.7%, kappa 0.86). Only 24 cases were human-labelled. "
    "Both disagreements were cases I labelled correct that the judge scored partially correct, so "
    "they ran in the strict direction, but two disagreements are too few to call the judge biased."
)
new_rel = (
    "- **Judge reliability (from `human_labels` across 40 labelled cases):** human label counts are "
    "`correct`: 29, `partially_correct`: 6, `wrong`: 4, and `hallucinated`: 1, with 37/40 exact "
    "score matches (`27` full-pass agreements at `1.0`, `6` partial agreements at `0.5`, and `4` "
    "zero-score agreements at `0.0`; `2` human `correct` cases scored `0.5` and `1` human "
    "`hallucinated` case scored `0.0`)."
)

if old_rel in text:
    text = text.replace(old_rel, new_rel, 1)
    print("Updated: Judge reliability line")
else:
    print("Warning: exact Judge reliability line not matched; inspect lines 15-18 manually")

drops_note = (
    "\n### Verified score drops (`run_20261117_110249_a29a22` -> `run_20261118_021953_c80e1b`)\n"
    "- `add-004` (`dev`, `numeric_policy`, `correctness`): `1.0` -> `0.5`\n"
    "- `gen-068` (`dev`, `numeric_policy`, `correctness`): `1.0` -> `0.5`\n"
    "- `gen-096` (`dev`, `direct_factual`, `correctness`): `1.0` -> `0.5`\n"
    "- `human-02` (`dev`, `paraphrased`, `correctness`): `0.5` -> `0.0` (shifted from return-shipping policy details to a clarifying question)\n"
    "- `human-04` (`dev`, `paraphrased`, `correctness`): `1.0` -> `0.0`\n"
)

if "### Verified score drops" not in text:
    if "\n## 6. What I would do for a client" in text:
        text = text.replace("\n## 6. What I would do for a client", drops_note + "\n## 6. What I would do for a client", 1)
        print("Added: Verified score drops section before Section 6")
    else:
        text = text + drops_note
        print("Appended: Verified score drops section")

path.write_text(text, encoding="utf-8")
