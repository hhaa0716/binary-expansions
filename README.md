# Binary expansions, Fourier moments and variance

English · [中文](README.zh-CN.md)　|　Research manuscripts v1.0　|　2026-12-13

Papers [CC BY 4.0](LICENSE-CC-BY-4.0) · Code [MIT](LICENSE-MIT)

Which finite words recur in a real number's binary expansion, and how much can its defining formula tell us about them? These three self-contained manuscripts study digit counts after taking powers, the information in Fourier moments of doubling orbits, and minimum variance at a prescribed mean.

| No. | Manuscript | English | Chinese | Source |
|:---:|:---|:---:|:---:|:---:|
| 01 | Binary Block Counts in Powers of Lacunary Series | [PDF](01-powers/powers-en.pdf) | [PDF](01-powers/powers-zh.pdf) | [TeX](01-powers/) |
| 02 | Fourier Moments and Forbidden Runs for the Doubling Map | [PDF](02-fourier/fourier-en.pdf) | [PDF](02-fourier/fourier-zh.pdf) | [TeX](02-fourier/) |
| 03 | A Sharp Digit-Change Remainder for Minimum Variance Under the Doubling Map | [PDF](03-variance/variance-en.pdf) | [PDF](03-variance/variance-zh.pdf) | [TeX](03-variance/) |

**Motivation and scope**　The motivating question is whether `11` occurs infinitely often in the binary expansion of $\sqrt{2}$. Paper 01 proves this property for cubes of a class of lacunary series. Paper 02 quantifies the information available from Fourier moments. Paper 03 derives a sharp inequality involving adjacent digits. The question for $\sqrt{2}$ and the stronger question of its normality remain unresolved by these manuscripts.

## Main results

### 01　How cubing creates adjacent ones

Let $x=\sum_{i\ge1} 2^{-u_i}$, where the positive integers $u_i$ satisfy $u_{i+1}\ge\lambda u_i$ for some $\lambda>1$. Write $B=B_N(x)$ for the number of ones in the first $N$ fractional binary digits and $C_N(11;y)$ for the number of overlapping occurrences of `11` contained in that prefix of $y$. Theorem 1.1 treats every fixed word containing a one and every nonconstant polynomial with nonnegative integer coefficients. In particular, for fixed positive integers $d$,

$$
B_N(x^d)=\frac{s_2(d!)}{d!}B^d+O_{\lambda,d}(B^{d-1}),
$$

where $s_2$ is the binary digit sum. A triple of distinct indices has six permutations. Since $6=(110)_2$, its isolated contribution explains the leading terms $B^3/3$ for ones and $B^3/6$ for `11` in the cube.

For $K=\sum_{i\ge1}2^{-2^i}$, whose first term is $1/4$, Theorem 3.1 also gives an exact formula for $n\ge4$,

$$
C_{2^n}(11;K^3)=(n-3)^2+\binom{n-1}{3}+\binom{n-4}{2}.
$$

The higher-power coefficient in [Rivoal 2008, p. 102](https://doi.org/10.1017/S1446788708000591) was a numerical prediction. The [2009 question on p. 60](https://www.numdam.org/item/10.5802/acirm.10.pdf#page=7) starts the sum at $i=0$, giving $K+1/2$. Both conventions give the same leading asymptotic term. The exact formula above uses $K$.

### 02　How many Fourier moments can detect a forbidden run?

Repeat a nonconstant binary word of length $N$ periodically and consider its orbit measure under $t\mapsto 2t\bmod 1$. For each fixed $r\ge2$, the worst-case Fourier cutoff needed to distinguish such an orbit containing $r$ consecutive ones from every invariant measure avoiding the run is $\Theta_r(\log N)$. The lower bound in Theorem 1.1 gives **exact equality of low-order moments** with a convex combination of avoiding periodic measures.

Theorem 1.3 establishes the exponential boundary-distance estimate behind this result. Theorem 5.1 treats infinite expansions separately, using the normalized trigonometric tests in (5.1). For `11`, with degree limited to a sufficiently small constant times $\log(N+1)$, the set of false negatives has Hausdorff dimension $\log_2((1+\sqrt5)/2)$.

### 03　How much variance remains above the minimum?

Let $\mu$ be a doubling-invariant probability of reduced rational mean $\rho=p/q\in(0,1)$, with the endpoint convention in the paper. Let $S_\rho$ be the corresponding balanced periodic measure. For $t$ distributed according to $\mu$, write $g$ for the probability that the first two binary digits of the fractional part $\{(2^q-1)t\}$ differ. Extending [Jenkinson's minimum-variance result](https://doi.org/10.4310/MRL.2008.v15.n5.a6), Theorem 1.1 gives

$$
\operatorname{Var}(\mu)-\operatorname{Var}(S_\rho)
\ge \frac{2^q}{12(2^q-1)^2}\,g .
$$

The coefficient is optimal even for single periodic orbits of mean exactly $p/q$. Theorem 8.1 fixes $g$ as well and takes the infimum over all invariant probabilities satisfying the constraints. As $g$ decreases to zero, the least excess above the linear bound has order $g\,2^{-a_q/g}$, where $a_2=3$ and $a_q=2$ for $q\ge3$. The matching upper bound uses mixtures. Corollary 9.1 applies the periodic inequality to counts of `11`.

## Reproduce the checks

Run the commands below from the repository root. Verification uses only the Python 3.10+ standard library.

```sh
python -B scripts/verify.py
```

This checks the labels, references and displayed mathematics in each language pair, runs the three exact-arithmetic checks and compares their output with the [saved logs](checks/expected/). The largest sparse cube calculation may use several hundred MB of RAM. Run `python -B checks/verify_cubes.py --small` for a shorter cube check.

| Program | Coverage |
|:---|:---|
| [Cubes](checks/verify_cubes.py) | 520 direct integer prefix comparisons. Both exact formulas for $4\le n\le120$. Matching sparse supports of upper and lower bounds certify the longest prefixes. |
| [Fourier moments](checks/verify_fourier.py) | Example 1.2 in the fifteenth cyclotomic field. Interval tests on all 8,166 nonconstant binary words of lengths 2 through 12 for each $r=2,3,4,5$. |
| [Variance](checks/verify_variance.py) | 2,801,322 periodic inequalities, 114 sharpness samples, 78 tent-map cycles and 616 two-orbit mixtures. |

These checks cover finite examples and consistency of the two editions. The proofs of the general statements appear in the papers.

## Build the PDFs

All six PDFs are included. Rebuilding requires a full TeX Live installation with XeLaTeX, `kpsewhich`, `ctex`, Fandol and TeX Gyre fonts. Install the [Python build dependencies](requirements.txt) in a virtual environment.

```sh
python -m pip install -r requirements.txt
python scripts/build.py
```

To build just the Chinese version of Paper 02, run `python scripts/build.py --paper 02-fourier --lang zh`. Each paper has two entry points, `en.tex` and `zh.tex`, with text in `body-en.tex` and `body-zh.tex` and a shared bibliography in `refs.tex`. The [style directory](style/) holds the common layout and edition information. The build saves logs under `.build/` and updates the PDFs in each paper directory.

## Edition note

These unsigned research manuscripts have not undergone external peer review. Priority has not been established. AI tools assisted the mathematical exploration, drafting, translation and verification.

## Licensing

Each license applies to the files listed below.

| Materials | License |
| --- | --- |
| Papers in `01-powers/`, `02-fourier/` and `03-variance/`, including PDFs, LaTeX sources and bibliographies, both READMEs and the sample outputs in `checks/expected/` | [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0) |
| Verification programs in `checks/*.py`, build tools in `scripts/`, shared templates in `style/` and project configuration files | [MIT](LICENSE-MIT) |

**Attribution for the papers.** The manuscripts have no personal byline. When sharing a paper or an adaptation, credit the project, link to the source and license, and identify any changes. Keep existing notices and indications of earlier changes. An example for an unchanged copy of Paper 01 follows.

> *Binary Block Counts in Powers of Lacunary Series*, [binary-expansions](https://github.com/hhaa0716/binary-expansions/tree/main/01-powers), v1.0. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Unmodified.

For copies or substantial portions of the software, retain the copyright and permission notices in [LICENSE-MIT](LICENSE-MIT).

The licenses cover only rights the project can grant. Third-party material, including embedded fonts and works cited in the papers, remains subject to its own terms. No exclusive rights are claimed over mathematical facts, concepts or methods.
