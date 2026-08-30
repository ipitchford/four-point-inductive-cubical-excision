# Replay receipt

`REPLAY_RECEIPT.json` is the environment-neutral canonical mathematical
result. It is bound to release object
`ep-research:four-point-inductive-cubical-excision:v0.2.0-candidate` and
contains no Python, Node, operating-system, timestamp, or TeX metadata.

The stable result records:

- `i(A)={11}` and `i(B)={00,01,10}`;
- continuous cube counts in dimensions 0, 1, 2:
  `A=(3,5,11)`, `B=(3,5,11)`, `L=(2,2,2)`, `X=(4,8,24)`;
- relative normalized basis counts `(B,L)=(1,2,4)` and
  `(X,A)=(1,2,8)`;
- integral `H_1(B,L)=Z`, detected by `lambda(eta)=2`;
- integral `H_1(X,A)=0`, with identity-square boundary `(1,-1)`;
- `d1=[-1 -1]`, source `d2=0`, and target
  `im d2=Z(1,-1)^T` in the declared basis;
- `d^2=0` on all four source and all eight target relative degree-two basis
  elements; and
- six semantic corruptions rejected by Python and JavaScript.

`run_all.sh` first verifies the frozen package, then writes regenerated stable
results and volatile runtime receipts to a temporary or user-selected build
directory. It compiles a disposable PDF and checks semantic content; PDF byte
identity is not claimed across build paths or environments. Complete
path-and-hash inventories before and after replay verify that the frozen source
tree is unchanged.

The JavaScript result is a separately implemented producer-side concordance
check, not an independent reimplementation.
