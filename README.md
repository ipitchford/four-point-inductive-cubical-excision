# A four-point failure of `(J_+, boxdot)`-cubical excision

This Evidence Press candidate gives an exact counterexample to
interior-cover excision for the normalized cubical singular homology of Čech
closure spaces built from the directed interval `J_+` and the inductive
product, with integral coefficients.

For

```text
X = J_+ boxdot J_+
A = {10, 01, 11}
B = {00, 10, 01}
L = A intersect B = {10, 01},
```

the package proves

```text
H_1(B,L) = Z,   H_1(X,A) = 0,
```

so inclusion induces the non-injective zero map `Z -> 0`.

Candidate version DOI: <https://doi.org/10.5281/zenodo.22171896>. Repository:
<https://github.com/ipitchford/four-point-inductive-cubical-excision>.

## Read first

- `four-point-inductive-cubical-excision-paper.pdf` and `paper.tex`: canonical scholarly note.
- `paper.md`: aligned accessible rendering of the mathematical argument.
- `STATUS.md` and `ASSURANCE.md`: exact claim and assurance ceiling.
- `SOURCE_CORRESPONDENCE.md`: definition-by-definition match to the source.
- `NOVELTY_REPORT.md`: bounded priority search and unresolved novelty status.
- `REPLAY_RECEIPT.json`: machine-readable exact enumeration receipt.

## Replay

The recorded producer environment uses Python 3.14 and Node.js 25. The Linux
CI matrix is Python 3.11/3.13 with Node.js 20/22. Other versions are not claimed
as tested. A LaTeX installation with `latexmk` is needed only to rebuild the
PDF; the mathematical verifiers require no third-party Python or JavaScript
packages.

For a lightweight mathematical replay:

```sh
python3 verify_counterexample.py
python3 -O verify_counterexample.py
node verify_counterexample.mjs
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

For the complete package, manifest, concordance, inventory and PDF replay:

```sh
bash run_all.sh
```

The command verifies the frozen manifest before and after replay and writes
all regenerated results, runtime metadata and TeX outputs to a temporary
directory. To retain those disposable outputs, use
`bash run_all.sh --build-dir build/local`. The frozen tree is not rewritten.

The Python program and a separately implemented producer-side JavaScript
concordance check encode the finite closure spaces and enumerate all
continuous normalized cubes through dimension two. Both reject the six named
semantic mutations. This same-producer agreement is not independent
reimplementation.

The written proof does not depend on enumeration: a vertex-potential cocycle
detects the source class, while the identity square fills it in the target.

## Scope

This package does not claim a result for the categorical product, other
interval objects (`J_1` or `I`), symmetric graph closures, all possible
cubical-homology conventions, or historical priority. It has not received
external peer review or formal proof-assistant verification. Novelty and
historical priority remain unresolved because related work is listed in
preparation.

Code is MIT licensed.  The manuscript and documentation are dedicated to the
public domain under CC0; see `LICENSES.md`.

Suggested citation: Anonymous (2026), *A four-point failure of
`(J_+, boxdot)`-cubical excision*, version 0.2.0-candidate, Evidence Press,
<https://doi.org/10.5281/zenodo.22171896>.
