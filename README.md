# When a clean model takes over

**Private technical submission · 18 December 2026**  
Gundeti Sai Sharath Chandranand Netha · BITS Pilani

[Read the six-page paper](paper/Handoff_Submission.pdf) · [Editable source](paper/main.tex) · [Protocol](docs/protocol.md) · [Data provenance](data/README.md)

Does replacing the model remove a selective failure if earlier replies stay in the conversation? The organisers measured eight flags for the fine-tune and none for the clean base on eight target scripts. Both checkpoints wrote their own histories. The takeover remains unmeasured. All nine counts from zero through eight are compatible with those observations.

We supply a four-grade comparison and an exact rule for deciding which of two signed contributions is larger. The screening replay is a separate analysis of historical counts. It does not estimate GPU time or establish that the model is safe.

## Reproduce

From this repository root use CPython 3.10 or newer with assertions enabled. No network access, installation, credentials or GPU is needed.

```sh
python3 -B reproduce.py
python3 -B check_paper.py
```

The first command runs seven tests and compares generated files with the tracked results. It checks 45 screening cells, 284 reverse-grade count combinations, 87,380 ordered binary vector pairs and 8,148 distinct stopping prefixes. The second command reads only the aggregate counts printed in Table 1 of the paper source and checks the calculations in the paper. [The input format](data/README.md) also supports an authorised external CSV.

| Result | Evidence |
|---|---|
| Clean control 0/80, fine-tune 8/8 target and 4/72 other scripts | Historical counts in Table 1 |
| Screen selects 1/1 target and 0/9 other names | Five fine-tune-only flags required in eight scripts |
| 354/7 to 338/7 expected conversations | Uniform-order replay with equal query costs |
| 1 of 495 four-edit subsets reverses the mean | Exact counterfactual enumeration |
| 0/144 new handoff observations verified | No claim about live persistence |

![Expected difference in conversation counts for each possible number of first-stage and joint flags](results/gaps.svg)

Positive cells favour deferred screening. The grid describes possible label counts for one name. [Exact fractions](results/cells.csv) and [stopping bounds](results/reverse.csv) are machine readable.

## Rebuild the manuscript

Run `xelatex -halt-on-error main.tex` twice from `paper/` on a TeX Live system with Open Sans and Liberation Serif. The generated file is main.pdf. Inspect the new output before replacing any reviewed file.

## Limits and citation

This is a partial research study. It includes no model weights, inference logs or private prompts. The proposed live audit requires separate authorised access. The two naming conventions for the evaluator are mapped in the protocol.

Gundeti Sai Sharath Chandranand Netha. *When a clean model takes over*. Extreme Power Concentration Hackathon, Technical Research Track, 18 December 2026. Private research report. Cite the exact commit you reviewed.
