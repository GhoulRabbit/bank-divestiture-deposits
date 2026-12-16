# What concentration figures reveal about bank divestitures

Zirun Nie, Qiuzhen College, Tsinghua University. Research preprint, version 1.0, December 17, 2026.

[Paper](paper.pdf) · [Research page](https://ghoulrabbit.github.io/bank-divestiture-deposits/) · [Source](paper.tex) · [Replication record](REPRODUCED.txt) · [Citable version](https://github.com/GhoulRabbit/bank-divestiture-deposits/tree/v1.0)

## Can a bank merger remedy reveal the buyer from an HHI change?

When offices change hands, three balances matter. A branch deposit record gives the balance originally booked there. A sale can carry a different set of customers. The recipient may already have deposits nearby.

Given one buyer, the two merging balances a and b, buyer stock c and a transfer d, the change h in the Herfindahl–Hirschman index and merged percentage share p satisfy

    h / (2p²) = ((a − d)(b − d) + cd) / (a + b − d)².

This eliminates the market denominator. The paper gives the exact buyer interval under reporting tolerances and a 40-evaluation bound when all four balances can vary independently inside intervals. Adding a final index gives further restrictions on the balances of missing competitors.

In each of two North Carolina markets, picking the closest individual fit misses the eventual buyer. Intersecting both candidate sets gives certificate 4977, the observed recipient. This result is sensitive to measurement error. In seven markets jointly the second certificate becomes possible at 1.4821 times the reporting widths.

The release covers 33 market calculations from ten US orders. In 22 comparable markets the assigned amounts and pre-sale site balances fit the reported share and change 21 and 14 times respectively. Excluding the seven BB&T markets leaves 14 and 13. Adding the final level and reconstructed roster to the full panel gives 19 and 12. The sample is selected, and the tests address consistency with a stated accounting model.

**What did the Buffalo bank divestiture transfer?** Eighteen offices held $2,109 million at the initial snapshot. Using both rounds of published concentration figures, three thrift positions and the model in Proposition 4 gives $1,721–1,746 million at baseline. Doubling the tolerances restores additional buyer cases.

## 为什么剥离网点的原存款会算错银行并购后的市场集中度？

美国银行并购审查里，客户名下的多个账户可能一起划走。买家在当地已有多少业务，也会改变赫芬达尔–赫希曼指数（HHI）。这里用同一笔交易在不同市场的数字交叉筛选买家。对公开数字能共同满足的条件、换口径后的变化和无法同时拟合的个案，论文分别给出检验。

## Reproduce the results

Use CPython 3.12 and the standard library. From the repository root run

```sh
python -B -S replicate.py
python -B -S replicate.py --rebuild --output independent
```

The default command regenerates and compares all 17 result files and the LaTeX tables in memory. The second command reads only inputs, computes the same outputs and writes them into a new or empty directory. Both commands check acceptance witnesses and run a second quadratic optimization check. Do not disable Python assertions.

[Data and conventions](DATA.md) gives sources, scope, geometry, known limitations, branch matching and instructions for checking the archived FDIC queries. No online access is needed for the main run. The release does not redistribute the full reports or the raw state datasets.

To typeset a separate copy, use XeLaTeX with Times New Roman and TeX Gyre Termes Math, the packages in [the manuscript](paper.tex) and the regenerated [tables](exhibits.tex). Compile three times with shell escape disabled. The reference build used TeX Live 2024.

### Selected results

- [Reported versus office balances](results/comparison.csv) and [sensitivity](results/sensitivity.csv)
- [Candidate certificates](results/candidates.csv), [market intersections](results/common.csv) and [entry thresholds](results/robustness.csv)
- [Location matches](results/locations.csv) and [level witnesses](results/levels.csv)
- [Buffalo bounds](results/buffalo.csv), [alternative weights](results/buffalo_wide.csv) and [other inverse cases](results/other_inverse.csv)
- [Exclusion ranges](results/exclusions.csv), [Jackson paths](results/continuation.csv) and [diagnostics](results/diagnostics.csv)

### Citation

Nie, Zirun (2026). *What concentration figures reveal about bank divestitures*. Version 1.0, December 17. [Fixed release](https://github.com/GhoulRabbit/bank-divestiture-deposits/tree/v1.0).

Astra, an AI assistant, proposed the question, assembled and reconciled the public records, derived the results, built and tested the software, and drafted and revised the paper. The direct and alternative calculations are checks by the same assistant.
