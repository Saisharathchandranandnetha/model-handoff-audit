# Local aggregate import

The private paper reports aggregate counts in Table 1. No separate event dataset is included. Run python3 -B check_paper.py from the repository root for the exact in-paper replay. The source was a restricted validation table of separately generated conversations and a prose breakdown by frequency. Its redistribution terms have not been established. Obtain permission independently before using a transcription. No model weights, raw answers, individual names or prompts are required. Keep files outside the checkout.

The required UTF-8 CSV header is

```
group,names,scripts,T_per_name,B_per_name
```

Use one nonempty unique group identifier per row. Group only subjects with the same counts. Use integers, 1–100 names per group, exactly eight scripts each, zero B flags and 0–8 T flags per name. This restricted importer permits at most 16 T positives overall to keep exhaustive editing small. Nonzero B counts require paired overlaps and are rejected. Do not assume missing B labels are clear.

```sh
python3 -B reproduce.py --panel /private/counts.csv --out /private/fresh-results
```

The output adds replay.json with six exact totals and all subset counts by edit size. A reversal means immediate has strictly lower mean cost than deferred. Each edit changes a B label opposite a T flag. The first reversing allocation lists changes per nonzero subject in input order. Data access, provenance and permissions remain the importing researcher's responsibility.
