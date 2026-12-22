# Reproducing the divestiture calculations

The programs use CPython 3.12 with assertions enabled and no third-party packages. Use a clean checkout of [v2.0](https://github.com/GhoulRabbit/bank-divestiture-deposits/tree/v2.0). Both default commands are offline and leave the release files unchanged.

```sh
python -B -S replicate.py
python -B -S reconstruct.py
```

To generate fresh copies without reading the supplied tables, use new output paths.

```sh
python -B -S replicate.py --rebuild --output base-run
python -B -S reconstruct.py --output split-run
```

Compare `base-run/results` with `results`, `base-run/exhibits.tex` with `exhibits.tex` and `split-run` with `extension`. CSV line endings are LF. Fractions in the files are exact. An empty fraction or threshold means infeasible in the tested range when it occupies a numeric result field. A zero is a feasible unsplit solution in a minimum-split calculation.

## Inputs

[DATA.md](DATA.md) covers the original 33 calculations, weights, baseline errors and source links. The separate Banner–Starbuck application uses pages 6 and 9–10 of [FRB Order 2015-23](https://www.federalreserve.gov/newsevents/pressreleases/files/orders20150903a1.pdf). The input [order.csv](validation/order.csv) omits the credited sale and buyer. [initial.csv](validation/initial.csv) holds the June 2014 geographic extract. [follow.csv](validation/follow.csv) holds the June 2016 lookups by state and unique branch identifier for the three seller offices. An unmatched identifier stays blank. The public [Washington bank summary, p. 18](https://dfi.wa.gov/sites/default/files/banks/bulletins/2015-summary.pdf) and [HomeStreet filing](https://www.sec.gov/Archives/edgar/data/1518715/000151871516000227/R11.htm) give a separate check. The original sales were already public when the exercise was designed.

The [first log](data/queries.csv) records 28 FDIC state-year responses. The [additional log](validation/queries.csv) records four, with street addresses included in the selected fields. Query parameters are fixed in [extract.py](extract.py). To fetch the two sets to a separate cache run the following. Omit `--fetch` to reuse existing state files.

```sh
python -B -S extract.py --fetch --cache state-cache
python -B -S walla.py --fetch --cache state-cache
```

The service can revise historical files. Raw file hashes include response metadata. Both programs compare the selected observations, leaving the releases intact. In the paper's clean run the input files were rebuilt from the cached public responses. The order transcriptions, market definitions and source rosters were supplied. [REPRODUCED.txt](REPRODUCED.txt) records the scope.

## Conventions

Amounts are USD millions and percentage shares are on a 0–100 scale. The default radius gives 0.05 percentage point on the merged share and one point on either side of the HHI change and final level. The transfer band is taken from each order row. The historical office sum is a different benchmark. The level model fixes the bank roster and allows the stated number of additional nonnegative credit-union balances. Counts of all resulting institutions and the separate unadjusted HHI are diagnostic checks. They do not enter that model. No screen uses recipient capacity, regulatory suitability, private supervisory adjustments or behavioral predictions.

The identifier `outside` is one representative of institutions with zero positions throughout a block. The code also allows distinct fresh entrants where specified. An identical stock need not imply an identical name. All candidate universes exclude the two original parties.

### Rounded releases

[segments.py](segments.py) intersects closed intervals with quadratic inequalities. The term `root(a,b,c,s)` means the lower (s = -1) or upper (s = 1) root of a primitive irreducible quadratic. [remedy.py](remedy.py) implements the projection. [packages.py](packages.py) enumerates office subtotals. [screens.py](screens.py) computes the following.

- [lead.csv](extension/lead.csv) lists every lead by order, test and number of additional recipients. For a positive upper tick j, j divided by the denominator passes and (j−1) divided by the denominator fails. A blank upper tick means failure through 1/2. The last field gives the obstructing markets just below the threshold or at 1/2 when infeasible.
- [partners.csv](extension/partners.csv) gives feasible secondary buyers at the one-partner upper tick under the first admissible thrift assignment shown. An unsplit market reports that no partner is needed.
- [offices.csv](extension/offices.csv) lists pro rata subsets conditional on the linked offices. The maximum over markets is repeated for a lead when all markets pass. Equal subtotals need one representative only.
- [frictions.csv](extension/frictions.csv) gives local thresholds under free or incumbent-only partner choice. The separate office-weight sensitivity always allows an entrant. Each entry uses at most one partner.

### Same-input comparisons

[twins.py](twins.py) holds the roster and transfer amount fixed when comparing the two plans. It permits the pro rata deviations stated in the paper for the separate whole-office exercise. The reference is the linked single buyer. The starting HHI and share are fixed automatically. There is no presumption that every starting calculation fits an order.

- [twins.csv](extension/twins.csv) compares different leads at some amount in each market and at every amount. The local partner may vary with the market and amount. The fixed partner is one certificate across the order, with zero transfer permitted. The fraction can vary in both experiments.
- [assignments.csv](extension/assignments.csv) brackets the fractions and total variation distances at the endpoints of each stated interval. CresCom (57135) works with the sharp split cap, Carter (58596) with the sharp total variation budget at 5%. The amount-dependent pair uses Woodforest (23220) up to 1100 and First Bank (15019) above 1100.
- [witnesses.csv](extension/witnesses.csv) uses seven original amount and market-total witnesses. Opposite signs bracket an exact root of the expanded ledger difference. The flat cases match at zero. [raw_roster.csv](extension/raw_roster.csv) keeps unadjusted calculations distinct.
- [moment_exclusions.csv](extension/moment_exclusions.csv) lists failures of necessary bounds allowing arbitrarily many partners and up to a quarter point between HHIs. [cubic_bounds.csv](extension/cubic_bounds.csv) gives the resulting Winston–Salem lower bounds on the cubic difference.
- [crosscheck.py](crosscheck.py) uses the earlier subdivision method, the reduced ratio test, an edge calculation at fixed market size, direct balance ledgers, a two-against-two integer example and tests for singletons and nearly coincident roots. Its probes check implementation. The finite decision proof is in the paper.

### Walla Walla

[walla.py](walla.py) uses bank totals to produce [walla_inverse.csv](extension/walla_inverse.csv) before matching old offices in [walla_sites.csv](extension/walla_sites.csv). The former brackets the amount from above at the infimum and from below at the supremum, in units of 0.00000001 million. The latter also computes minimum symmetric proportional transfer deviations below 100% on the stated grid. The program opens the later linkage only after computing both screens and writes the check to [walla_check.csv](extension/walla_check.csv).

## Paper

Run XeLaTeX three times on [paper.tex](paper.tex) in the project root, using Times New Roman, TeX Gyre Termes Math and the packages in the preamble. The LaTeX tables inherited from the first release are in [exhibits.tex](exhibits.tex). The new tables are in the main source and report rounded values of calculations in the additional files. Check integrity with [SHA256SUMS](SHA256SUMS). PDF metadata may vary across builds. The recorded comparison used layout text and all rendered pages.

Astra, an AI assistant from OpenAI, implemented both calculation paths and performed the replication. Reproducibility here concerns the stated arithmetic and public-data extraction. The actual allocation is established by transaction records.
