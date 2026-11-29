# Reproducing data in "A Monitoring Method Based on FDALM and Its Application in the Sintering Process of Ternary Cathode Material" with a random number generator

**Summary**

- All 1,000 points of Figure 6 (page 14), a two-class scatter plot titled "Process data classification diagram", are reproduced on both axes: 2,000 of 2,000 plotted coordinates agree with a MATLAB random stream (`rng(0)`, `randn`) to within one coordinate step of the PDF (0.03 pt).
- The recipe is two bivariate normal samples with round constants: 850 "Class 1" circles from mean (0, 0) and covariance [0.1 −0.06; −0.06 0.1], then 150 "Class 2" stars from mean (0.5, 0.4) and covariance [0.1 0.06; 0.06 0.1]. They use four consecutive windows of the stream, draws 14400 to 16399.
- The paper presents the figure as the classified process data of a sintering roller kiln: "All the data in this paper come from the industrial platform carried out in our laboratory." It does not say the plotted points were generated or simulated.
- The 850 + 150 = 1,000 points equal the size of the "normal data interval" the paper classifies, and the plotted pair is correlated (r = −0.165 over all 1,000 points), unlike the scores of a principal-component projection of one data set.

## Paper

Ning Chen, Fuhai Hu, Jiayao Chen, Kai Wang, Chunhua Yang, Weihua Gui. "A Monitoring Method Based on FDALM and Its Application in the Sintering Process of Ternary Cathode Material". *Sensors* 22(19): 7203 (2022). DOI: [10.3390/s22197203](https://doi.org/10.3390/s22197203). Europe PMC: [PMC9573695](https://europepmc.org/article/PMC/PMC9573695).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values are the plotted points of Figure 6, read from the vector graphics of the open-access article PDF (`extract_figure_points.py`; the PDF itself is not redistributed). The axes are "First Dimension" and "Second Dimension"; the legend names "Class 1" (open circles) and "Class 2" (blue stars). What the paper says about them:

- Caption: "Figure 6. Process data classification diagram."
- 5.1. Model Building: "All the data in this paper come from the industrial platform carried out in our laboratory." and "The data in the normal data interval, that is, the 1st–1000th data, is used to classify the data set. The result shows that the data is divided into two categories. In order to visualize the division effect, the data is subjected to PCA dimension reduction, and the contribution is 99%. The first two-dimensional variables of the data are visualized, as shown in Figure 5." (The text says Figure 5; the plot captioned Figure 6 is the one that shows two classes.)
- Data Availability Statement: "The data presented in this study are available upon request from the first author. The data are not publicly available due to intellectual property protection."

The paper does not say the plotted points were simulated, randomly generated or illustrative. The only "simulate" wording refers to the model ("each mode is simulated by a high-order Markov state chain") and to continuous faults.

## Finding

```matlab
rng(0);                                    % same as rng('default'): Mersenne Twister, seed 5489
randn(14400, 1);                           % 14400 draws are consumed before the figure's data (use unknown)
mu1 = [0 0];      sigma1 = [0.1 -0.06; -0.06 0.1];
mu2 = [0.5 0.4];  sigma2 = [0.1  0.06;  0.06 0.1];
% mvnrnd(mu, sigma, n) is randn(n, 2) * chol(sigma) + mu
class1 = randn(850, 2) * chol(sigma1) + repmat(mu1, 850, 1);   % Class 1, circles: draws 14400-16099
class2 = randn(150, 2) * chol(sigma2) + repmat(mu2, 150, 1);   % Class 2, stars:   draws 16100-16399
```

- **Distributions.** Each class is a bivariate normal, `randn(n, 2) * chol(Sigma) + mu`, which is also what `mvnrnd(mu, Sigma, n)` computes. The first column of the `randn` matrix is the first n draws, the second column the next n.
- **Stream positions** (0-based draws after `rng(0)`): Class 1 first dimension 14400–15249, second dimension 15250–16099; Class 2 first dimension 16100–16249, second dimension 16250–16399. The points keep the order in which the PDF draws them.
- **Free fit.** Fitting each coordinate on the two draw windows with no assumed constants returns the round values (observation 2), for example −0.1897 z1 + 0.2530 z2 for Class 1's second dimension against −0.1897, 0.2530 from the round covariance.
- **Not derived.** Every coordinate is a direct function of its own draws; no column is computed from another published column.
- **Not stated in the paper.** The paper never says that the plotted points were simulated.

`python replay.py` (NumPy only; MATLAB's `randn` is rebuilt in the script) or `octave --no-gui --quiet replay.m` ends with:

```
2000 of 2000 plotted coordinates reproduced within one PDF coordinate step (0.03 pt)
```

## Published vs generated values

"Published" is the coordinate read off the plotted point through the axes' tick marks; "generated" is the recipe's output (`compare.csv` has the unrounded values). First and last rows of each class are shown.

<table>
<tr><th rowspan="2">class</th><th rowspan="2">point</th><th rowspan="2">draws (first, second)</th><th colspan="2">First Dimension</th><th colspan="2">Second Dimension</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>Class 1</td><td>1</td><td>14400, 15250</td><td>0.1069</td><td>0.1068</td><td>-0.3902</td><td>-0.3903</td></tr>
<tr><td>Class 1</td><td>2</td><td>14401, 15251</td><td>-0.0849</td><td>-0.0849</td><td>0.3308</td><td>0.3305</td></tr>
<tr><td>Class 1</td><td>3</td><td>14402, 15252</td><td>0.4975</td><td>0.4977</td><td>0.2089</td><td>0.2088</td></tr>
<tr><td colspan="7">(rows between: see compare.csv)</td></tr>
<tr><td>Class 1</td><td>849</td><td>15248, 16098</td><td>0.0087</td><td>0.0088</td><td>-0.0798</td><td>-0.0799</td></tr>
<tr><td>Class 1</td><td>850</td><td>15249, 16099</td><td>-0.2816</td><td>-0.2816</td><td>-0.1216</td><td>-0.1216</td></tr>
<tr><td>Class 2</td><td>1</td><td>16100, 16250</td><td>1.0462</td><td>1.0463</td><td>0.8119</td><td>0.8117</td></tr>
<tr><td>Class 2</td><td>2</td><td>16101, 16251</td><td>0.9169</td><td>0.9169</td><td>0.9107</td><td>0.9109</td></tr>
<tr><td>Class 2</td><td>3</td><td>16102, 16252</td><td>0.8397</td><td>0.8396</td><td>0.7870</td><td>0.7870</td></tr>
<tr><td colspan="7">(rows between: see compare.csv)</td></tr>
<tr><td>Class 2</td><td>149</td><td>16248, 16398</td><td>0.4194</td><td>0.4194</td><td>0.2785</td><td>0.2786</td></tr>
<tr><td>Class 2</td><td>150</td><td>16249, 16399</td><td>0.3925</td><td>0.3927</td><td>0.2699</td><td>0.2702</td></tr>
</table>

## Figure overlays

Red ring: a published point the generator reproduces; black `+`: the generated value; grey ring: a point that is not reproduced (none).

![Figure 6: 1000 of 1000 points reproduced](overlays/figure_6_overlay.png)

Figure 6 of Chen et al. 2022 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Resolution of the read-out.** The circle centres and tick marks lie on a grid of 0.03 pt (offset 0.024 pt) to within 0.005 pt, so a plotted coordinate carries about 0.03 pt of rounding (0.0003 on the first axis, 0.00048 on the second). The largest published − generated difference is 0.0272 pt.
2. **The constants are round.** A free least-squares fit gives ±0.3162 and 0.2530 for the factors, ±0.1897 for the cross term, and means 0, 0 and 0.500, 0.400, matching the Cholesky factors of covariances 0.1 / ±0.06 and means (0, 0), (0.5, 0.4).
3. **Stream position matters.** The same recipe started 1 to 40 draws earlier or later reproduces 0 points in both classes; at the right position it reproduces 850 and 150.
4. **Class sizes and covariance.** 850 + 150 = 1,000. The sample correlation within Class 1 is −0.603 (generating value −0.600) and within Class 2 +0.692 (+0.600). Over all 1,000 points var(First) = 0.1316, var(Second) = 0.1221, covariance −0.0209, correlation −0.165. Scores of a principal-component projection of one data set are mutually uncorrelated, with the first having the larger variance.
5. **The paper's own numbers.** The text and tables give no summary statistic of the plotted points (Tables 2 and 3 report FAR and FDR, not these coordinates), so there is nothing to recompute. Table 1 gives the normal data as "1st−1000th", the same count.

## Not explained

- **Draws 0–14399** are not used by any plotted point; what consumed them is unknown (other data, other figures, or earlier code in the same session).
- **Why a data figure is a draw.** The match shows the plotted coordinates equal the output of this generator. It does not show how they entered the paper: the figure could be an illustration of two clusters, a placeholder, or a projection that coincides with these draws.
- **The class labels** (which point is a circle or a star) are not explained by the draws; they follow the 850/150 split of the two samples.

## Open checks

- Whether the plotted pair is meant as the PCA scores of the 1,000 normal samples: if it is not, observation 4's contrast does not apply.
- The other figures with vector content (pages 5, 15 and 16) were not tested against this stream in this repository.
- The raw data are "available upon request from the first author"; a comparison with them is not possible here.
- The authors' code is not available, so `mvnrnd` versus `randn * chol` is inferred from the arithmetic only.

## Technical notes

- MATLAB's `rng(0)` equals `rng('default')`: the Mersenne Twister initialised with 5489. `randn` uses a 256-layer ziggurat on its 32-bit words; `replay.py` rebuilds it and matches an export from MATLAB itself over the 850 draws of the screen's finding to 5e-15. Under Octave, whose `randn` is a different algorithm, `replay.m` loads the same Mersenne Twister state (`mt19937_seed5489_state.txt`) into `zig_randn_from_state.m`.
- The tolerance of 0.03 pt was chosen as the PDF's own coordinate step, after looking at the data; observation 3 shows that wrong stream positions reproduce no points at this tolerance.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-29).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9573695.1/PMC9573695.1.pdf [page 14], x 'p14-fam0' | `matlab:normal`, seed 0, value = `297.1950336167033 + 31.69013072943071 * draw` | — | 14400–15249 | 0 of 849 |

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
| `Sensors-2022-PMC9573695-10.3390--s22197203-process-data-classification-diagram.csv` | the 1,000 plotted points read from the PDF (PDF coordinates and axis values) |
| `axes.csv` | tick marks of both axes, used for the calibration |
| `extract_figure_points.py` | reads the points and ticks from `sources/10.3390--s22197203.pdf` (PyMuPDF) |
| `replay.py` | regenerates the points with NumPy and compares every coordinate; writes `compare.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for every coordinate |
| `checks.py` | the supporting observations above |
| `readme_tables.py` | builds the table above from `compare.csv` |
| `make_overlays.py`, `overlays/figure_6_overlay.png` | the overlay figure |
| `requirements.txt` | `numpy`, `pymupdf`, `matplotlib` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was funded in part by the Key Program of National Natural Science Foundation of China (62033014) and in part by the Application Projects of Integrated Standardization and New Paradigm for Intelligent Manufacturing from the Ministry of Industry and Information Technology of China in 2016 and in part by the Fundamental Research Funds for the Central Universities of Central South University (2021zzts0700)."
