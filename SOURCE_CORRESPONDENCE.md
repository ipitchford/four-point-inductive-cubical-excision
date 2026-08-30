# Source correspondence

The primary mathematical source is Bubenik and Milicevic,
*Eilenberg--Steenrod homology and cohomology theories for Čech's closure
spaces* (arXiv:2112.13421).

| Package object | Source correspondence | Check |
|---|---|---|
| Closure, interior, and interior cover | Definitions 2.1, 2.3, and 2.12 | Finite smallest-neighbourhood criterion derived and replayed |
| Directed interval `J_+` | Definition 2.24 | Singleton closures copied exactly |
| Inductive product | Definition 2.26 | Canonical-neighbourhood formula derived from the definition |
| Cubical chains and degeneracies | Definition 3.41 | Normalized singular cubes through degree two enumerated |
| Boundary signs | Definition 3.41 | Identity-square boundary checked symbolically and by replay |
| Relative homology and excision map | Standard quotient complex; source excision discussion | Chain groups and inclusion map computed explicitly |

The source proves excision for its categorical-product cubical theory and, in
Remark 5.8 and Example 5.9, records an open inductive-product small-chain
question with a four-set obstruction. The present construction coarsens that
exact example: its subset `A={10,01,11}` is the source example's member
`D={01,11,10}`, and its subset `B={00,10,01}` is the union of the source
example's three lower members `{00}`, `{00,10}`, and `{00,01}`. The source
does not compute this two-set relative map; the candidate does.

The current AIM Problem 4.2 asks whether the Excision Axiom is true for cubical
homology of Čech closure spaces with respect to interior covers. This package
answers the named `(J_+, inductive product)` branch negatively.  It does not
assert that every possible reading or variant of the AIM question is thereby
settled.
