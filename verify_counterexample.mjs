#!/usr/bin/env node
// Separately implemented producer-side exact encoding of the witness.

import fs from "node:fs";
import process from "node:process";

const RELEASE_OBJECT_ID = "ep-research:four-point-inductive-cubical-excision:v0.2.0-candidate";

function fail(message) {
  throw new Error(message);
}

function powerset(values) {
  const out = [];
  for (let mask = 0; mask < (1 << values.length); mask += 1) {
    out.push(new Set(values.filter((_, i) => mask & (1 << i))));
  }
  return out;
}

function closure(space, subset) {
  const out = new Set();
  for (const point of subset) {
    for (const target of space.closures.get(point)) out.add(target);
  }
  return out;
}

function interior(space, subset) {
  const complement = new Set(space.points.filter((point) => !subset.has(point)));
  const closedComplement = closure(space, complement);
  return new Set(space.points.filter((point) => !closedComplement.has(point)));
}

function neighbourhood(space, point) {
  return new Set(space.points.filter((source) => space.closures.get(source).has(point)));
}

function validate(space) {
  if (closure(space, new Set()).size !== 0) fail(`${space.name}: c(empty) is nonempty`);
  const subsets = powerset(space.points);
  for (const subset of subsets) {
    const closed = closure(space, subset);
    for (const point of subset) if (!closed.has(point)) fail(`${space.name}: not extensive`);
    for (const other of subsets) {
      const union = new Set([...subset, ...other]);
      const unionClosure = closure(space, union);
      const joined = new Set([...closure(space, subset), ...closure(space, other)]);
      if ([...unionClosure].some((x) => !joined.has(x)) || [...joined].some((x) => !unionClosure.has(x))) {
        fail(`${space.name}: not additive`);
      }
    }
  }
}

const JPLUS = {
  name: "J_plus",
  points: ["0", "1"],
  closures: new Map([
    ["0", new Set(["0", "1"])],
    ["1", new Set(["1"])],
  ]),
};

const JMINUS = {
  name: "J_minus",
  points: ["0", "1"],
  closures: new Map([
    ["0", new Set(["0"])],
    ["1", new Set(["0", "1"])],
  ]),
};

function product(left, right, kind, name) {
  const points = left.points.flatMap((x) => right.points.map((y) => `${x}${y}`));
  const ns = new Map();
  for (const x of left.points) {
    for (const y of right.points) {
      const key = `${x}${y}`;
      const nx = neighbourhood(left, x);
      const ny = neighbourhood(right, y);
      const local = new Set();
      if (kind === "box") {
        for (const v of ny) local.add(`${x}${v}`);
        for (const u of nx) local.add(`${u}${y}`);
      } else {
        for (const u of nx) for (const v of ny) local.add(`${u}${v}`);
      }
      ns.set(key, local);
    }
  }
  const closures = new Map(points.map((source) => [
    source,
    new Set(points.filter((target) => ns.get(target).has(source))),
  ]));
  return { name, points, closures };
}

function subspace(space, subset, name) {
  const points = space.points.filter((point) => subset.has(point));
  const closures = new Map(points.map((point) => [
    point,
    new Set([...space.closures.get(point)].filter((target) => subset.has(target))),
  ]));
  return { name, points, closures };
}

function continuous(domain, codomain, cube) {
  const values = new Map(domain.points.map((point, i) => [point, cube[i]]));
  for (const source of domain.points) {
    const imageClosure = new Set([...domain.closures.get(source)].map((point) => values.get(point)));
    const targetClosure = codomain.closures.get(values.get(source));
    for (const point of imageClosure) if (!targetClosure.has(point)) return false;
  }
  return true;
}

function tuples(values, length) {
  if (length === 0) return [[]];
  return tuples(values, length - 1).flatMap((prefix) => values.map((value) => [...prefix, value]));
}

const POINT = { name: "point", points: [""], closures: new Map([["", new Set([""])]]) };
const X = product(JPLUS, JPLUS, "box", "X");

function domainFor(n, interval = JPLUS) {
  if (n === 0) return POINT;
  if (n === 1) return interval;
  if (n === 2) return product(interval, interval, "box", `${interval.name}_box_2`);
  fail(`unsupported cube dimension ${n}`);
}

function allCubes(codomain, n, interval = JPLUS) {
  const domain = domainFor(n, interval);
  return tuples(codomain.points, domain.points.length).filter((cube) => continuous(domain, codomain, cube));
}

function face(cube, coordinate, endpoint) {
  if (cube.length === 2) return [cube[endpoint]];
  if (cube.length !== 4) fail("faces are implemented only through dimension two");
  if (coordinate === 0) return endpoint === 0 ? [cube[0], cube[1]] : [cube[2], cube[3]];
  return endpoint === 0 ? [cube[0], cube[2]] : [cube[1], cube[3]];
}

function degenerate(cube, n) {
  if (n === 0) return false;
  return [...Array(n).keys()].some((coordinate) => JSON.stringify(face(cube, coordinate, 0)) === JSON.stringify(face(cube, coordinate, 1)));
}

function key(cube) {
  return cube.join(",");
}

function relativeBasis(ambient, subspacePoints, n) {
  return allCubes(ambient, n).filter((cube) => !degenerate(cube, n) && !cube.every((point) => subspacePoints.has(point)));
}

function boundary(cube, n, lowerBasis, subspacePoints) {
  const basisKeys = new Set(lowerBasis.map(key));
  const result = new Map();
  for (let coordinate = 0; coordinate < n; coordinate += 1) {
    const sign = (-1) ** (coordinate + 1);
    for (const [endpoint, coefficient] of [[0, sign], [1, -sign]]) {
      const f = face(cube, coordinate, endpoint);
      if (degenerate(f, n - 1)) continue;
      if (f.every((point) => subspacePoints.has(point))) continue;
      if (!basisKeys.has(key(f))) fail(`missing boundary face ${key(f)}`);
      result.set(key(f), (result.get(key(f)) ?? 0) + coefficient);
      if (result.get(key(f)) === 0) result.delete(key(f));
    }
  }
  return result;
}

function evaluateChainBoundary(chain, lowerBasis, subspacePoints) {
  const result = new Map();
  for (const [cube, scalar] of chain) {
    for (const [edge, coefficient] of boundary(cube, 1, lowerBasis, subspacePoints)) {
      result.set(edge, (result.get(edge) ?? 0) + scalar * coefficient);
      if (result.get(edge) === 0) result.delete(edge);
    }
  }
  return result;
}

validate(JPLUS);
validate(X);

const APOINTS = new Set(["10", "01", "11"]);
const BPOINTS = new Set(["00", "10", "01"]);
const LPOINTS = new Set(["10", "01"]);
const A = subspace(X, APOINTS, "A");
const B = subspace(X, BPOINTS, "B");
const L = subspace(X, LPOINTS, "L");
for (const space of [A, B, L]) validate(space);

const interiors = new Set([...interior(X, APOINTS), ...interior(X, BPOINTS)]);
if (interiors.size !== 4) fail("A and B do not form an interior cover");

const source = [0, 1, 2].map((n) => relativeBasis(B, LPOINTS, n));
const target = [0, 1, 2].map((n) => relativeBasis(X, APOINTS, n));
for (const [label, bases, relativeSubspace] of [
  ["source", source, LPOINTS],
  ["target", target, APOINTS],
]) {
  for (const square of bases[2]) {
    const first = [...boundary(square, 2, bases[1], relativeSubspace)].map(
      ([edgeKey, coefficient]) => [edgeKey.split(","), coefficient],
    );
    if (evaluateChainBoundary(first, bases[0], relativeSubspace).size !== 0) {
      fail(`${label} relative boundary does not square to zero`);
    }
  }
}
const ex = ["00", "10"];
const ey = ["00", "01"];
if (new Set(source[1].map(key)).size !== 2 || !source[1].map(key).includes(key(ex)) || !source[1].map(key).includes(key(ey))) {
  fail("unexpected source relative one-basis");
}
if (new Set(target[1].map(key)).size !== 2 || !target[1].map(key).includes(key(ex)) || !target[1].map(key).includes(key(ey))) {
  fail("unexpected target relative one-basis");
}
const eta = [[ex, 1], [ey, -1]];
if (evaluateChainBoundary(eta, source[0], LPOINTS).size !== 0) fail("eta is not a cycle");

const height = new Map([["00", 0], ["10", 1], ["01", -1]]);
const lambda = (edge) => height.get(edge[1]) - height.get(edge[0]);
if (lambda(ex) - lambda(ey) !== 2) fail("lambda(eta) is not two");
for (const square of source[2]) {
  let value = 0;
  for (const [edgeKey, coefficient] of boundary(square, 2, source[1], LPOINTS)) {
    value += coefficient * lambda(edgeKey.split(","));
  }
  if (value !== 0) fail("lambda detects a source relative boundary");
}

const identity = ["00", "01", "10", "11"];
const identityBoundary = boundary(identity, 2, target[1], APOINTS);
if (identityBoundary.get(key(ex)) !== 1 || identityBoundary.get(key(ey)) !== -1 || identityBoundary.size !== 2) {
  fail("identity square does not fill eta");
}

const categorical = product(JPLUS, JPLUS, "times", "categorical");
const categoricalInteriors = new Set([...interior(categorical, APOINTS), ...interior(categorical, BPOINTS)]);
if (categoricalInteriors.size === 4) fail("categorical-product mutation was accepted");

const damagedA = new Set(["01", "11"]);
const damagedInteriors = new Set([...interior(X, damagedA), ...interior(X, BPOINTS)]);
if (damagedInteriors.size === 4) fail("damaged-cover mutation was accepted");

const wrongCycle = [[ex, 1], [ey, 1]];
if (evaluateChainBoundary(wrongCycle, source[0], LPOINTS).size === 0) {
  fail("wrong-cycle mutation was accepted");
}

const reversedEdges = new Set(allCubes(X, 1, JMINUS).map(key));
if (reversedEdges.has(key(ex)) || reversedEdges.has(key(ey))) {
  fail("reversed-interval mutation was accepted");
}
const constantEdge = ["00", "00"];
const unnormalizedSourceOne = allCubes(B, 1).filter(
  (cube) => !cube.every((point) => LPOINTS.has(point)),
);
if (!unnormalizedSourceOne.map(key).includes(key(constantEdge)) || source[1].map(key).includes(key(constantEdge))) {
  fail("degeneracy-normalization mutation was accepted");
}
const unsignedIdentityBoundary = new Map();
for (let coordinate = 0; coordinate < 2; coordinate += 1) {
  for (const endpoint of [0, 1]) {
    const f = face(identity, coordinate, endpoint);
    if (degenerate(f, 1) || f.every((point) => APOINTS.has(point))) continue;
    unsignedIdentityBoundary.set(key(f), (unsignedIdentityBoundary.get(key(f)) ?? 0) + 1);
  }
}
if (unsignedIdentityBoundary.get(key(ex)) === 1 && unsignedIdentityBoundary.get(key(ey)) === -1 && unsignedIdentityBoundary.size === 2) {
  fail("unsigned-face-convention mutation was accepted");
}

const sourceD2 = source[2].map((square) => {
  const column = boundary(square, 2, source[1], LPOINTS);
  return [column.get(key(ex)) ?? 0, column.get(key(ey)) ?? 0];
});
const targetD2 = target[2].map((square) => {
  const column = boundary(square, 2, target[1], APOINTS);
  return [column.get(key(ex)) ?? 0, column.get(key(ey)) ?? 0];
});

const receipt = {
  schemaVersion: "2.0",
  releaseObjectId: RELEASE_OBJECT_ID,
  status: "PASS",
  theorem: "four-point-inductive-cubical-excision-counterexample",
  theory: {
    interval: "J_+",
    product: "inductive (boxdot)",
    normalization: "degenerate cubes quotiented out",
    coefficients: "Z",
    degree: 1,
  },
  interiorCover: {
    A: [...APOINTS].sort(),
    B: [...BPOINTS].sort(),
    interiorA: [...interior(X, APOINTS)].sort(),
    interiorB: [...interior(X, BPOINTS)].sort(),
  },
  relativeHomology: {
    "H1(B,L)": "Z, generated by [eta]",
    "H1(X,A)": "0",
    identityBoundary: { e_x: 1, e_y: -1 },
    lambdaEta: 2,
    inducedMap: "zero map Z -> 0; not injective",
  },
  enumeration: {
    continuousCubeCounts: Object.fromEntries([B, L, X, A].map((space) => [
      space.name,
      Object.fromEntries([0, 1, 2].map((n) => [n, allCubes(space, n).length])),
    ])),
    relativeBasisCounts: {
      "(B,L)": Object.fromEntries(source.map((basis, n) => [n, basis.length])),
      "(X,A)": Object.fromEntries(target.map((basis, n) => [n, basis.length])),
    },
  },
  negativeControlsRejected: 6,
  chainComplexChecks: {
    sourceRelative2BasisChecked: source[2].length,
    targetRelative2BasisChecked: target[2].length,
    boundarySquared: "zero on every relative 2-basis element",
  },
  matrixCertificate: {
    basis0: ["[00]"],
    basis1: ["e_x=(00->10)", "e_y=(00->01)"],
    d1: [[-1, -1]],
    sourceD2Basis: source[2].map((square) => `[${square.join(",")}]`),
    sourceD2Columns: sourceD2,
    sourceD2: "zero 2x4 matrix",
    targetD2Basis: target[2].map((square) => `[${square.join(",")}]`),
    targetD2Columns: targetD2,
    targetD2ImageGenerator: [1, -1],
    targetD2Image: "Z*(1,-1)^T",
    dimensionSufficiency: "H1=ker(d1)/im(d2), so dimensions 0, 1, and 2 suffice",
  },
};

const runtimeIndex = process.argv.indexOf("--runtime-output");
if (runtimeIndex !== -1) {
  const destination = process.argv[runtimeIndex + 1];
  if (!destination) fail("--runtime-output requires a path");
  fs.writeFileSync(destination, `${JSON.stringify({
    schemaVersion: "1.0",
    releaseObjectId: RELEASE_OBJECT_ID,
    measurementStatus: "measured",
    runtime: { node: process.version, platform: `${process.platform}-${process.arch}` },
  }, null, 2)}\n`);
}

process.stdout.write(`${JSON.stringify(receipt, null, 2)}\n`);
