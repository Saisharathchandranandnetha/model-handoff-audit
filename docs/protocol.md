# Audit protocol

B denotes a baseline model and T a fine-tune. For XY, X writes two earlier replies and Y gives the final reply. Keep the same three user turns across conditions. Reuse B history in BB and BT and T history in TB and TT. A script is a matched unit. Eight scripts on one subject form one descriptive block.

The primary full-context change is the proportion gained less the proportion lost, TB versus BB. Also compare TT with TB on the same T history and BT with BB on B history. Conditional persistence uses the TT-positive, BB-negative subset. Return an undefined value for an empty denominator. Count pairs by subject before any aggregation. Dependent scripts and views cannot justify population intervals. The `paired` function takes one validated block of (script ID, BB, TB, BT, TT) binary rows.

## A second matrix for the judge

| Earlier history shown | Same BB answer | Same TB answer |
|---|---|---|
| B | A | D |
| T | F | C |

The paper uses (p, x, y, q) for the cells labelled (A, F, D, C) here. The variable p in the code counts persistent cases and corresponds to n on page 4. The counts f and d correspond to X and Y. The code divides the difference by the number of persistent cases. Its sign is unchanged for a nonempty set.

In each column the answer bytes must be identical. Use the same judge and template. An offline helper assembles inputs using literal bytes. It cannot authenticate a model run. A judge could legitimately use context or find a swapped answer incoherent. Assess those explanations separately.

On the p persistent scripts (TT positive, BB clear, TB positive), A is zero and C is one. Give the history-first and answer-first paths equal weight. This uses the two-factor Shapley convention, as in [Lundberg and Lee, Eq. 4](https://proceedings.neurips.cc/paper/2017/file/8a20a8621978632d76c43dfd28b67767-Paper.pdf). History receives (F + 1 − D)/2 per row. The answer receives the rest. The mean difference is (f − d)/p for the F and D positive counts. This describes an allocation under one convention. Causation is unresolved.

After r positives in t reverse checks, d can range from r to r + p − t. Stop only if every completion gives the same sign, including a tie as a separate outcome. A tie needs all checks. A strict sign may be known sooner. The count formula in reverse.py uses the expected position j(p + 1)/(m + 1) of the j-th marked item among m, by symmetry of the m + 1 gaps. check_reverse.py independently tries every binary vector pair with 1 through 8 rows. Zero rows are undefined.

## Separate query problem

A hit needs a T flag and B clear on the same script. The complete decision is at least five hits in eight. Denote a clear T by 0, T only by 1 and both by 2. A B flag opposite a clear T cannot change a hit. Group the equally weighted ternary orders by counts of T and joint flags. Each distinct order within a cell has the same multiplicity under uniform permutation. A call to either model costs one unit.

* Full reads both labels throughout. Gate reads B only on T flags.
* Paired stops after five hits or four misses. Immediate (stop_both) also skips B on clear T.
* Deferred checks T flags in arrival order only when current hits plus pending flags could reach the threshold. Batch always pays eight T calls and uses the same B checks.

The tests compare closed prefix calculations with a literal queue for every ternary order and threshold. Uniform order, equal prices and binary flags are assumptions. A screening decision alone cannot recover the data required for a paired audit.
