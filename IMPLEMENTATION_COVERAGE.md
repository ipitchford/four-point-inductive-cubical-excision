# Producer implementation coverage

Both programs were developed inside one producer-coordinated workflow. The
JavaScript program is a separately implemented concordance check, not an
independent reimplementation in the Evidence Press assurance sense.

| Check | Python verifier | JavaScript concordance | Unit/audit suite |
|---|:---:|:---:|:---:|
| Derive the inductive square from singleton closures | Yes | Yes | Yes |
| Enumerate continuous cubes through dimension two | Yes | Yes | Yes |
| Quotient degeneracies and relative subspace cubes | Yes | Yes | Yes |
| Check every relative degree-two instance of `d^2=0` | Yes | Yes | Yes |
| Recover `d1=[-1 -1]` and the source zero `d2` | Yes | Yes | Yes |
| Recover `im d2(X,A)=Z(1,-1)^T` | Yes | Yes | Yes |
| Reject a damaged cover | Yes | Yes | Yes |
| Reject the wrong cycle `e_x+e_y` | Yes | Yes | Yes |
| Reject the categorical-product substitution | Yes | Yes | Yes |
| Reject reversal of the directed interval | Yes | Yes | Yes |
| Reject omission of degeneracy normalization | Yes | Yes | Yes |
| Reject an unsigned face convention | Yes | Yes | Yes |
| Bind the stable receipt to the release object | Yes | Yes | Yes |
| Check the manifest and release receipt | No | No | Yes |

Python and JavaScript require no third-party packages. Python, Node.js and the
optional LaTeX/PDF toolchain remain external runtime dependencies.

The two programs emit and compare the complete stable schema, including cover,
chain-complex and basis-to-column certificate fields.
