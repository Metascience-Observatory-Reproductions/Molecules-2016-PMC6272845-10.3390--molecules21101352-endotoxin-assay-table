# Reproducing data in "A Reliable Method for the Evaluation of the Anaphylactoid Reaction Caused by Injectable Drugs" with a random number generator

**Summary**

- 15 of the 21 printed values of the "Recovery (%)" column of Table 3 (rows 1-15, from "4% SHL injection" to "100% diammonium glycyrrhizinate injection") equal `round(100 + 20 z, 2)`, where `z` are consecutive draws of MATLAB's default normal stream (`rng(0); randn`). They come from 13 distinct draws, 21-33 (0-based); rows 5 and 6 repeat the values of rows 1 and 2.
- The paper presents the column as a measured result of the Limulus endotoxin assay ("Table 3. Endotoxin concentration in each injection."). It does not say the values were generated or simulated, and its text never discusses recovery.
- The detector's screen found nine of these values (rows 7-15); extending the match to rows 1-4 and 5-6 is new here. The other columns of rows 1-15 agree with each other (reaction times, coefficient of variation, "Contained") by the paper's own equation (2); rows 16-21 do not, and their Recovery values are not reproduced.

## Paper

Fang Wang, Zebin Weng, Cunyu Li, Guoping Peng. "A Reliable Method for the Evaluation of the Anaphylactoid Reaction Caused by Injectable Drugs". *Molecules* 2016, 21(10), 1352.
DOI: [10.3390/molecules21101352](https://doi.org/10.3390/molecules21101352) · Europe PMC: [PMC6272845](https://europepmc.org/article/PMC/PMC6272845)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 3 has 21 rows (seven injections at 4%, 20% and 100% concentration), with the columns "Sample Name", "Reaction Time (s)" (two readings), "Coefficient of Variation (%)", "Recovery (%)" and "Contained (EU/mL)". The caption reads "Endotoxin concentration in each injection." Section 2.3 (Measurement of Endotoxin in Each Injection): "The dynamic turbidity method was performed using Limulus amebocyte lysate, an aqueous extract of blood cells from Limulus polyphemus, for the detection and quantification of endotoxin in SHL injection, YXC injection, paclitaxel injection, levofloxacin injection, diammonium glycyrrhizinate injection (negative control), toad venom injection and amiodarone hydrochloride injection." It continues: "As shown in Table 3, the content of endotoxin in each injection is far lower than the limit value." Section 4.6 gives equation (2), "logT=2.9641−0.1837logC where T is the reaction time (s) and C is the endotoxin concentration (EU/mL)". The paper has no data availability statement and no text about recovery apart from the column heading. The only "randomly" sentences concern the allocation of animals to groups (Sections 4.7 and 4.8).

The full table is transcribed in `Molecules-2016-PMC6272845-10.3390--molecules21101352-endotoxin-assay-table.csv` (`extract_table.py` reads it from the article XML).

## Finding

The complete generating program, in MATLAB because the stream is MATLAB's default (the detector's MATLAB export of draws 25-33 agrees with the Python re-implementation to 1.8e-15). Note that GNU Octave's own `randn` is a different algorithm, so this block runs there but does not print the published numbers; `replay.m` loads the Mersenne Twister state and does:

```matlab
rng(0);                                % MATLAB's default stream (same as rng('default'))
z = randn(34, 1);                      % draws 1-34; draws 1-21 are not used by Table 3
recovery = zeros(15, 1);
recovery(1:4)  = 100 + 20 * z(22:25);  % rows 1-4 of "Recovery (%)"
recovery(5:6)  = recovery(1:2);        % rows 5-6 repeat the values of rows 1-2
recovery(7:15) = 100 + 20 * z(26:34);  % rows 7-15
printf('%.2f\n', recovery);
```

- **Distribution.** Normal, mean 100, SD 20 (round constants). A fit over the 13 distinct values gives 99.9991 + 19.9996 z.
- **Stream positions** (0-based): draws 0-20 are not used; rows 1-4 take draws 21-24; rows 5 and 6 take draws 21 and 22 again; rows 7-15 take draws 25-33. All rows 1-15 are `round(100 + 20 z, 2)` at the printed two decimals; the largest |published - generated| is 4.8e-3.
- **Derived columns.** None of the other columns is generated: reaction times are not reproduced by any generator, and CV and "Contained" follow from the reaction times (see Supporting observation 4).
- The paper does not say the Recovery values were simulated or generated, and does not name MATLAB.
- **Run.** `python replay.py` prints, as its last line, `15 of 15 cells reproduced.` `octave --no-gui --quiet replay.m` prints the same line.

## Published vs generated values

<table>
<tr><th rowspan="2">Row</th><th rowspan="2">Sample Name</th><th rowspan="2">Draw (0-based)</th><th colspan="2">Recovery (%)</th></tr>
<tr><th>published</th><th>generated, rounded as printed</th></tr>
<tr><td>1</td><td>4% SHL injection</td><td>21</td><td>75.85</td><td>75.85</td></tr>
<tr><td>2</td><td>20% SHL injection</td><td>22</td><td>114.34</td><td>114.34</td></tr>
<tr><td>3</td><td>100% SHL injection</td><td>23</td><td>132.60</td><td>132.60</td></tr>
<tr><td>4</td><td>4% YXC injection</td><td>24</td><td>109.78</td><td>109.78</td></tr>
<tr><td>5</td><td>20% YXC injection</td><td>21</td><td>75.85</td><td>75.85</td></tr>
<tr><td>6</td><td>100% YXC injection</td><td>22</td><td>114.34</td><td>114.34</td></tr>
<tr><td>7</td><td>4% paclitaxel injection</td><td>25</td><td>120.69</td><td>120.69</td></tr>
<tr><td>8</td><td>20% paclitaxel injection</td><td>26</td><td>114.54</td><td>114.54</td></tr>
<tr><td>9</td><td>100% paclitaxel injection</td><td>27</td><td>93.93</td><td>93.93</td></tr>
<tr><td>10</td><td>4% levofloxacin injection</td><td>28</td><td>105.88</td><td>105.88</td></tr>
<tr><td>11</td><td>20% levofloxacin injection</td><td>29</td><td>84.25</td><td>84.25</td></tr>
<tr><td>12</td><td>100% levofloxacin injection</td><td>30</td><td>117.77</td><td>117.77</td></tr>
<tr><td>13</td><td>4% diammonium glycyrrhizinate injection</td><td>31</td><td>77.06</td><td>77.06</td></tr>
<tr><td>14</td><td>20% diammonium glycyrrhizinate injection</td><td>32</td><td>78.62</td><td>78.62</td></tr>
<tr><td>15</td><td>100% diammonium glycyrrhizinate injection</td><td>33</td><td>83.81</td><td>83.81</td></tr>
</table>

All 15 cells are in `compare.csv` (published, exact generated value, difference).

## Supporting observations (`python checks.py`)

1. **Re-implementation.** The re-implemented `randn` gives 0.5377 1.8339 -2.2588 0.8622 first (MATLAB's documented values) and agrees with the MATLAB export of draws 25-33 to 1.8e-15.
2. **Evidence.** Screening rows 1-4 and 7-15 as one 13-value column against every indexed generator and seed gives one hit: `matlab:normal`, seed 0, offset 21 (about 94.9 bits of excess evidence, a chance rate of about 10^-28.6; saved under `screen/`). The same screen over the reaction times, CVs and "Contained" values gives no hit.
3. **Repeated values.** The 21 printed Recovery values are 19 distinct ones: 75.85 (rows 1 and 5) and 114.34 (rows 2 and 6). Rows 1 and 5 have different reaction times (2708, 2729; 2098, 2233), as do rows 2 and 6.
4. **Other columns against equation (2).** With equation (2) and the coefficient of variation computed as sample SD / mean x 100 of the two reaction times, rows 1-15 reproduce all 8 printed CVs and all 8 printed "Contained" values exactly; rows 16-21 reproduce 0 of 5 CVs and 0 of 5 "Contained" values (for example row 16: CV printed 1.74, recomputed 1.71; Contained printed 0.0195, recomputed 0.0192; row 21 prints "-" for the CV, where the two times give 8.36). The Recovery values are reproduced in rows 1-15 and in none of rows 16-21.
5. **Recovery range.** 75.85 to 132.60 over all 21 rows (mean 99.28, SD 17.62); rows 1-15 alone have mean 99.95 and SD 19.38.
6. **Rows 16-21.** No affine window `a + b z` of the first 20,000 MATLAB draws, in either direction, reproduces the six values at two decimals.

## Not explained

- **Recovery, rows 16-21** (4% toad venom to 100% amiodarone hydrochloride: 109.76, 94.97, 85.83, 118.82, 87.18, 88.96): not reproduced by MATLAB's stream (Supporting observation 6) and, being only six values, too short for the detector to screen on their own. They may come from another generator or a different procedure, or be measured values.
- **CV and "Contained" in rows 16-21** differ slightly from what the printed reaction times and equation (2) give (Supporting observation 4). Possible reasons include more than two readings per sample, a different rounding, or corrections made after the table was computed; none is checked.
- **Draws 0-20** are not used by any cell of Table 3. Whether they feed another table or figure of the paper is not known.
- **Rows 5 and 6** repeat the values of rows 1 and 2 instead of the draws that follow; why is not explained.
- What "Recovery (%)" means in this table: the paper gives no spike-recovery procedure, and the values sit in a table of assay readings.

## Open checks

- Whether the authors' earlier work (a thesis or conference paper by the same authors on the same assay) contains Table 3 with different values: not searched.
- Whether any plotted data in Figures 2-7 of the paper reproduce from draws 0-20 or from later draws: not checked here.
- The raw assay records behind Table 3 are not published; they would settle what the column contains.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF screen, 2026-11-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- MATLAB's `rng(0)` and `rng('default')` both start the Mersenne Twister MT19937 from `init_genrand(5489)`; the detector calls this seed 0. `randn` is MATLAB's ziggurat (256 layers) on that generator: per draw two 32-bit words, a layer index from the second word, a 53-bit signed mantissa from both, a wedge test with one 53-bit uniform where needed. The recipe is `matlab_randn` in `replay.py`; NumPy's `RandomState(5489)` only supplies the raw words.
- Stream positions in `replay.py`, `compare.csv` and the text are 0-based; `replay.m` and the code block use 1-based indices (draw 21 is `z(22)`).
- The detector's own screen reported nine values, a block at offset 25; its block's first draw is row 7.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC6272845.1/PMC6272845.1.pdf [page 6], column 'p6 col@x426 y153' | `matlab:normal`, seed 0, value = `100 + 20 * draw` | — | 25–33 | 9 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Molecules-2016-PMC6272845-10.3390--molecules21101352-endotoxin-assay-table.csv` | Table 3 transcribed from the article XML |
| `extract_table.py` | writes that CSV from `sources/` (the article XML) |
| `replay.py` | NumPy-only replay of rows 1-15 of "Recovery (%)"; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `compare.csv` | published, exact generated value and difference for each of the 15 cells |
| `checks.py` | the supporting observations above |
| `readme_tables.py` | builds the table of the README from `compare.csv` |
| `screen/` | the CSVs given to `rngdetect screen` and its output |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgments). "This work was supported by the National Natural Science Foundation of China (No. 81373980 and 30973972) and the Specialized Research Fund for the Doctoral Program of Higher Education of China (No. 20123237110009) and the grant from the Jiangsu Collaborative Innovation Center of Chinese Medicinal Resources Industrialization (No. ZDXMHT-1-7)."
