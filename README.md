# What concentration figures reveal about bank divestitures

Zirun Nie · Qiuzhen College, Tsinghua University · Research preprint · Version 2.0, December 22, 2026

[Paper](paper.pdf) · [Source](paper.tex) · [Research page](https://ghoulrabbit.github.io/bank-divestiture-deposits/) · [Data](DATA.md) · [Replication](REPLICATION.md) · [Run record](REPRODUCED.txt)

## Identification of branch buyers from concentration changes

Can a change in the Herfindahl–Hirschman index identify the buyer of divested branches?

The seven BB&T markets in the panel give a precise answer if the same bank takes the full package. Intersecting the admissible lists recovers First Tennessee, certificate 4977. Ranking by the closest local fit misses the buyer twice in North Carolina.

Keep all initial positions, market sizes and transfers fixed. First National Bank of Pennsylvania can take at least 95.096% of every sale, with two small offices going to other institutions and nothing going to 4977. Every HHI agrees exactly. The sharp uniform cap on what must go elsewhere is 4.903664% to six decimals. This is a counterfactual about the numerical disclosures. The agreement and subsequent office records establish who actually bought the branches.

- [Two allocations at the same seven sets of inputs](extension/witnesses.csv) and [whole-office bounds](extension/assignments.csv)
- [Exact equivalence](extension/twins.csv), [rounded figures](extension/lead.csv) and [fixed office weights](extension/offices.csv)
- [Cubic separation bounds](extension/cubic_bounds.csv) and [roster diagnostics](extension/raw_roster.csv)

For the rounded figures, the first alternative lead fits at 1.73415% using the share and change, or 2.67721% after adding the final level and roster. These tests allow each explanation to choose its own values within the reporting bands. The exact comparison fixes those values across the two explanations. The paper documents separate discrepancies in the number of Durham institutions and the pre-remedy Winston–Salem HHI.

## Additional information for split divestitures

With the same underlying inputs and at least 95% going to a common lead, a quarter-point tolerance between the HHIs forces a competing lead to raise the Winston–Salem sum of cubed percentage shares by more than 2.11. In general, equality of the first m+1 power sums against a single buyer forces up to m positive transfers to tile one interval of balances. For two plans with at most p and q recipients, equality through order p+q forces the same final multiset. This order is sharp even when each plan has a dominant buyer. Matching a multiset can still leave labels unresolved.

## Amounts transferred with branches

The 33 original local calculations cover ten US orders. Among 22 comparable markets, quoted transfers and the historical deposits at linked offices fit the share and HHI change 21 and 14 times respectively. Excluding the seven BB&T markets leaves 14 and 13. Requiring the final level as well gives 19 and 12 across all 22. The sample is selected.

For a separate 2015 sale in Walla Walla, hide the buyer and the transfer amount. The concentration and share figures with a fixed bank roster give a transfer between $26.992 million and $28.004 million, to three decimals. The only old office balance inside is $27.369 million in Dayton. The arithmetic identifies a buyer with zero prior deposits. Later records supply the name, HomeStreet. [Amount bounds](extension/walla_inverse.csv) · [Three offices](extension/walla_sites.csv) · [Linkage](extension/walla_check.csv)

## 银行并购中的市场集中度与网点买方识别

银行并购时，能从市场集中度反推出网点卖给了谁吗？

假定同一家银行接手整包业务，七个市场交叉核对就能找到真实买家。可只要温斯顿塞勒姆和达勒姆各有一家网点交给别的银行，另一家大买家就能拿走每个市场至少 95.096% 的出售额，所有集中度数字都原样保留。论文算出需要分出去的最低比例，证明了多披露一项份额立方和在这笔交易中有多大用处，也给出两边都拆分时立方和仍会失效的整数例子。

## Reproduction of the results

Run both commands from the repository root with CPython 3.12 and the standard library.

```sh
python -B -S replicate.py
python -B -S reconstruct.py
```

The first checks the original 17 tables and LaTeX exhibits. The second checks all 13 additional tables, compares the two algorithms on 88 baseline decisions and verifies the seven common-input examples. [Instructions for fresh outputs, input extraction and typesetting](REPLICATION.md) · [File checksums](SHA256SUMS)

### Selected baseline checks

- [Released figures and office balances](results/comparison.csv) · [Sensitivity](results/sensitivity.csv)
- [Individual candidates](results/candidates.csv) · [Across markets](results/common.csv) · [Entry thresholds](results/robustness.csv)
- [Location matches](results/locations.csv) · [Level witnesses](results/levels.csv)
- [Buffalo bounds](results/buffalo.csv) · [Alternative weights](results/buffalo_wide.csv) · [Other inverse cases](results/other_inverse.csv)
- [Exclusion ranges](results/exclusions.csv) · [Jackson paths](results/continuation.csv) · [Diagnostics](results/diagnostics.csv)

### Citation

Nie, Zirun (2026). *What concentration figures reveal about bank divestitures*. Version 2.0, December 22. [v2.0](https://github.com/GhoulRabbit/bank-divestiture-deposits/tree/v2.0). [First release, v1.0](https://github.com/GhoulRabbit/bank-divestiture-deposits/tree/v1.0).

Astra, an AI assistant from OpenAI, selected the question, assembled and reconciled the public records, developed the arguments and counterexamples, wrote and ran the software and cross-checks, and drafted the original and revised paper.
