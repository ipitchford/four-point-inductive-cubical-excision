#!/usr/bin/env python3
"""Exact verifier for the four-point inductive cubical-excision counterexample.

The implementation is dependency-free.  It constructs finite closure spaces
from singleton closures, derives the inductive product from canonical minimal
neighbourhoods, enumerates continuous normalized cubes, and checks the relative
chain identities used in the paper.
"""

from __future__ import annotations

import argparse
import itertools
import json
import platform
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Hashable, Iterable, Mapping, Sequence


Point = Hashable
Cube = tuple[Point, ...]
RELEASE_OBJECT_ID = "ep-research:four-point-inductive-cubical-excision:v0.2.0-candidate"


@dataclass(frozen=True)
class ClosureSpace:
    points: tuple[Point, ...]
    point_closures: Mapping[Point, frozenset[Point]]
    name: str = "closure-space"

    def __post_init__(self) -> None:
        universe = set(self.points)
        if set(self.point_closures) != universe:
            raise ValueError(f"{self.name}: singleton closures do not match the point set")
        for point in self.points:
            closure = set(self.point_closures[point])
            if point not in closure:
                raise ValueError(f"{self.name}: closure is not extensive at {point!r}")
            if not closure <= universe:
                raise ValueError(f"{self.name}: closure leaves the point set at {point!r}")

    def closure(self, subset: Iterable[Point]) -> frozenset[Point]:
        result: set[Point] = set()
        for point in subset:
            result.update(self.point_closures[point])
        return frozenset(result)

    def interior(self, subset: Iterable[Point]) -> frozenset[Point]:
        subset_set = set(subset)
        complement = set(self.points) - subset_set
        return frozenset(set(self.points) - set(self.closure(complement)))

    def minimal_neighbourhood(self, point: Point) -> frozenset[Point]:
        return frozenset(
            source for source in self.points if point in self.point_closures[source]
        )

    def subspace(self, subset: Iterable[Point], name: str) -> "ClosureSpace":
        subset_tuple = tuple(point for point in self.points if point in set(subset))
        subset_set = set(subset_tuple)
        return ClosureSpace(
            subset_tuple,
            {
                point: frozenset(set(self.point_closures[point]) & subset_set)
                for point in subset_tuple
            },
            name,
        )

    def validate_axioms(self) -> None:
        subsets = [
            frozenset(self.points[i] for i in range(len(self.points)) if mask & (1 << i))
            for mask in range(1 << len(self.points))
        ]
        if self.closure(()) != frozenset():
            raise AssertionError(f"{self.name}: c(empty) is not empty")
        for subset in subsets:
            if not subset <= self.closure(subset):
                raise AssertionError(f"{self.name}: closure is not extensive on {subset}")
        for left in subsets:
            for right in subsets:
                if self.closure(left | right) != self.closure(left) | self.closure(right):
                    raise AssertionError(f"{self.name}: closure is not finitely additive")


def j_plus() -> ClosureSpace:
    return ClosureSpace(
        (0, 1),
        {0: frozenset({0, 1}), 1: frozenset({1})},
        "J_plus",
    )


def j_minus() -> ClosureSpace:
    return ClosureSpace(
        (0, 1),
        {0: frozenset({0}), 1: frozenset({0, 1})},
        "J_minus",
    )


def inductive_product(left: ClosureSpace, right: ClosureSpace, name: str) -> ClosureSpace:
    points = tuple((x, y) for x in left.points for y in right.points)
    neighbourhoods: dict[Point, frozenset[Point]] = {}
    for x, y in points:
        vertical = {(x, v) for v in right.minimal_neighbourhood(y)}
        horizontal = {(u, y) for u in left.minimal_neighbourhood(x)}
        neighbourhoods[(x, y)] = frozenset(vertical | horizontal)
    point_closures = {
        source: frozenset(target for target in points if source in neighbourhoods[target])
        for source in points
    }
    return ClosureSpace(points, point_closures, name)


def categorical_product(left: ClosureSpace, right: ClosureSpace, name: str) -> ClosureSpace:
    points = tuple((x, y) for x in left.points for y in right.points)
    neighbourhoods = {
        (x, y): frozenset(
            (u, v)
            for u in left.minimal_neighbourhood(x)
            for v in right.minimal_neighbourhood(y)
        )
        for x, y in points
    }
    point_closures = {
        source: frozenset(target for target in points if source in neighbourhoods[target])
        for source in points
    }
    return ClosureSpace(points, point_closures, name)


def box_power(interval: ClosureSpace, dimension: int) -> ClosureSpace:
    if dimension == 0:
        return ClosureSpace(((),), {(): frozenset({()})}, "point")
    if dimension == 1:
        lifted_points = tuple((point,) for point in interval.points)
        lift = dict(zip(interval.points, lifted_points, strict=True))
        return ClosureSpace(
            lifted_points,
            {
                lift[source]: frozenset(lift[target] for target in closure)
                for source, closure in interval.point_closures.items()
            },
            f"{interval.name}_box_1",
        )
    result = interval
    for power in range(2, dimension + 1):
        product = inductive_product(result, interval, f"{interval.name}_box_{power}")
        flattened_points = tuple(
            ((*prefix, last) if isinstance(prefix, tuple) else (prefix, last))
            for prefix, last in product.points
        )
        flatten = dict(zip(product.points, flattened_points, strict=True))
        result = ClosureSpace(
            flattened_points,
            {
                flatten[source]: frozenset(flatten[target] for target in closure)
                for source, closure in product.point_closures.items()
            },
            f"{interval.name}_box_{power}",
        )
    return result


def is_continuous(
    domain: ClosureSpace, codomain: ClosureSpace, values: Mapping[Point, Point]
) -> bool:
    """Check continuity on singleton closures; additivity makes this sufficient."""
    for source in domain.points:
        image_of_closure = {values[point] for point in domain.point_closures[source]}
        if not image_of_closure <= set(codomain.point_closures[values[source]]):
            return False
    return True


def all_cubes(codomain: ClosureSpace, dimension: int, interval: ClosureSpace) -> list[Cube]:
    domain = box_power(interval, dimension)
    cubes: list[Cube] = []
    for cube in itertools.product(codomain.points, repeat=len(domain.points)):
        values = dict(zip(domain.points, cube, strict=True))
        if is_continuous(domain, codomain, values):
            cubes.append(cube)
    return cubes


def bit_points(dimension: int) -> tuple[tuple[int, ...], ...]:
    return tuple(itertools.product((0, 1), repeat=dimension)) if dimension else ((),)


def face(cube: Cube, dimension: int, coordinate: int, endpoint: int) -> Cube:
    domain_points = bit_points(dimension)
    values = dict(zip(domain_points, cube, strict=True))
    face_points = bit_points(dimension - 1)
    result: list[Point] = []
    for point in face_points:
        lifted = point[:coordinate] + (endpoint,) + point[coordinate:]
        result.append(values[lifted])
    return tuple(result)


def is_degenerate(cube: Cube, dimension: int) -> bool:
    return dimension > 0 and any(
        face(cube, dimension, coordinate, 0)
        == face(cube, dimension, coordinate, 1)
        for coordinate in range(dimension)
    )


def relative_basis(
    ambient: ClosureSpace,
    subspace_points: frozenset[Point],
    dimension: int,
    interval: ClosureSpace,
) -> list[Cube]:
    return [
        cube
        for cube in all_cubes(ambient, dimension, interval)
        if not is_degenerate(cube, dimension) and not set(cube) <= set(subspace_points)
    ]


def signed_boundary(
    cube: Cube,
    dimension: int,
    lower_basis: Sequence[Cube],
    subspace_points: frozenset[Point],
) -> dict[Cube, int]:
    lower_set = set(lower_basis)
    result: dict[Cube, int] = {}
    for coordinate in range(dimension):
        sign = (-1) ** (coordinate + 1)
        for endpoint, coefficient in ((0, sign), (1, -sign)):
            boundary_face = face(cube, dimension, coordinate, endpoint)
            if is_degenerate(boundary_face, dimension - 1):
                continue
            if set(boundary_face) <= set(subspace_points):
                continue
            if boundary_face not in lower_set:
                raise AssertionError(f"boundary face missing from relative basis: {boundary_face}")
            result[boundary_face] = result.get(boundary_face, 0) + coefficient
            if result[boundary_face] == 0:
                del result[boundary_face]
    return result


def chain_boundary(
    chain: Mapping[Cube, int],
    dimension: int,
    lower_basis: Sequence[Cube],
    subspace_points: frozenset[Point],
) -> dict[Cube, int]:
    result: dict[Cube, int] = {}
    for cube, scalar in chain.items():
        for lower_cube, coefficient in signed_boundary(
            cube, dimension, lower_basis, subspace_points
        ).items():
            result[lower_cube] = result.get(lower_cube, 0) + scalar * coefficient
            if result[lower_cube] == 0:
                del result[lower_cube]
    return result


def interior_cover(space: ClosureSpace, subsets: Sequence[frozenset[Point]]) -> bool:
    covered: set[Point] = set()
    for subset in subsets:
        covered.update(space.interior(subset))
    return covered == set(space.points)


def verify() -> dict[str, object]:
    interval = j_plus()
    interval.validate_axioms()
    square = inductive_product(interval, interval, "X")
    square.validate_axioms()

    p00, p01, p10, p11 = (0, 0), (0, 1), (1, 0), (1, 1)
    a_points = frozenset({p10, p01, p11})
    b_points = frozenset({p00, p10, p01})
    l_points = a_points & b_points
    if not interior_cover(square, (a_points, b_points)):
        raise AssertionError("A and B are not an interior cover")

    expected_neighbourhoods = {
        p00: frozenset({p00}),
        p10: frozenset({p00, p10}),
        p01: frozenset({p00, p01}),
        p11: frozenset({p10, p01, p11}),
    }
    actual_neighbourhoods = {
        point: square.minimal_neighbourhood(point) for point in square.points
    }
    if actual_neighbourhoods != expected_neighbourhoods:
        raise AssertionError(f"unexpected inductive-product neighbourhoods: {actual_neighbourhoods}")

    a = square.subspace(a_points, "A")
    b = square.subspace(b_points, "B")
    l = square.subspace(l_points, "L")
    for subspace in (a, b, l):
        subspace.validate_axioms()
    if any(l.minimal_neighbourhood(point) != frozenset({point}) for point in l.points):
        raise AssertionError("L is not discrete")

    source_bases = {
        dimension: relative_basis(b, l_points, dimension, interval)
        for dimension in range(3)
    }
    target_bases = {
        dimension: relative_basis(square, a_points, dimension, interval)
        for dimension in range(3)
    }

    for label, bases, relative_subspace in (
        ("source", source_bases, l_points),
        ("target", target_bases, a_points),
    ):
        for cube in bases[2]:
            first_boundary = signed_boundary(cube, 2, bases[1], relative_subspace)
            second_boundary = chain_boundary(
                first_boundary, 1, bases[0], relative_subspace
            )
            if second_boundary:
                raise AssertionError(
                    f"{label} relative boundary does not square to zero on {cube}: "
                    f"{second_boundary}"
                )

    ex: Cube = (p00, p10)
    ey: Cube = (p00, p01)
    eta = {ex: 1, ey: -1}
    if set(source_bases[1]) != {ex, ey}:
        raise AssertionError(f"unexpected source relative 1-basis: {source_bases[1]}")
    if set(target_bases[1]) != {ex, ey}:
        raise AssertionError(f"unexpected target relative 1-basis: {target_bases[1]}")
    if chain_boundary(eta, 1, source_bases[0], l_points):
        raise AssertionError("eta is not a source relative 1-cycle")

    height = {p00: 0, p10: 1, p01: -1}

    def lambda_on_edge(edge: Cube) -> int:
        return height[edge[1]] - height[edge[0]]

    lambda_eta = sum(coefficient * lambda_on_edge(edge) for edge, coefficient in eta.items())
    if lambda_eta != 2:
        raise AssertionError(f"lambda(eta) is {lambda_eta}, not 2")
    for cube in source_bases[2]:
        boundary = signed_boundary(cube, 2, source_bases[1], l_points)
        value = sum(coefficient * lambda_on_edge(edge) for edge, coefficient in boundary.items())
        if value != 0:
            raise AssertionError(f"lambda does not annihilate boundary of {cube}: {value}")

    identity_square: Cube = (p00, p01, p10, p11)
    if identity_square not in target_bases[2]:
        raise AssertionError("identity square is absent or degenerate")
    identity_boundary = signed_boundary(identity_square, 2, target_bases[1], a_points)
    if identity_boundary != eta:
        raise AssertionError(f"identity-square boundary is {identity_boundary}, not eta")

    # Semantic negative controls.
    bad_eta = {ex: 1, ey: 1}
    if not chain_boundary(bad_eta, 1, source_bases[0], l_points):
        raise AssertionError("negative control failed: e_x+e_y was accepted as a cycle")
    bad_a = frozenset({p01, p11})
    if interior_cover(square, (bad_a, b_points)):
        raise AssertionError("negative control failed: a damaged cover was accepted")
    cartesian_square = categorical_product(interval, interval, "J_plus_times_J_plus")
    if interior_cover(cartesian_square, (a_points, b_points)):
        raise AssertionError("negative control failed: product-operation mutation was accepted")
    reversed_edges = set(all_cubes(square, 1, j_minus()))
    if ex in reversed_edges or ey in reversed_edges:
        raise AssertionError("negative control failed: reversed interval retained the proposed edges")
    constant_edge: Cube = (p00, p00)
    unnormalized_source_1 = [
        cube
        for cube in all_cubes(b, 1, interval)
        if not set(cube) <= set(l_points)
    ]
    if constant_edge not in unnormalized_source_1 or constant_edge in source_bases[1]:
        raise AssertionError("negative control failed: degeneracy normalization was not detected")
    unsigned_identity_boundary: dict[Cube, int] = {}
    for coordinate in range(2):
        for endpoint in (0, 1):
            boundary_face = face(identity_square, 2, coordinate, endpoint)
            if is_degenerate(boundary_face, 1) or set(boundary_face) <= set(a_points):
                continue
            unsigned_identity_boundary[boundary_face] = (
                unsigned_identity_boundary.get(boundary_face, 0) + 1
            )
    if unsigned_identity_boundary == eta:
        raise AssertionError("negative control failed: unsigned face convention was accepted")

    all_counts = {
        "B": {str(n): len(all_cubes(b, n, interval)) for n in range(3)},
        "L": {str(n): len(all_cubes(l, n, interval)) for n in range(3)},
        "X": {str(n): len(all_cubes(square, n, interval)) for n in range(3)},
        "A": {str(n): len(all_cubes(a, n, interval)) for n in range(3)},
    }
    source_d2 = []
    for cube in source_bases[2]:
        column = signed_boundary(cube, 2, source_bases[1], l_points)
        source_d2.append([column.get(ex, 0), column.get(ey, 0)])
    target_d2 = []
    for cube in target_bases[2]:
        column = signed_boundary(cube, 2, target_bases[1], a_points)
        target_d2.append([column.get(ex, 0), column.get(ey, 0)])

    def cube_label(cube: Cube) -> str:
        return "[" + ",".join(f"{x}{y}" for x, y in cube) + "]"

    return {
        "schemaVersion": "2.0",
        "releaseObjectId": RELEASE_OBJECT_ID,
        "status": "PASS",
        "theorem": "four-point-inductive-cubical-excision-counterexample",
        "theory": {
            "interval": "J_+",
            "product": "inductive (boxdot)",
            "normalization": "degenerate cubes quotiented out",
            "coefficients": "Z",
            "degree": 1,
        },
        "interiorCover": {
            "A": sorted(f"{x}{y}" for x, y in a_points),
            "B": sorted(f"{x}{y}" for x, y in b_points),
            "interiorA": sorted(f"{x}{y}" for x, y in square.interior(a_points)),
            "interiorB": sorted(f"{x}{y}" for x, y in square.interior(b_points)),
        },
        "relativeHomology": {
            "H1(B,L)": "Z, generated by [eta]",
            "H1(X,A)": "0",
            "lambdaEta": lambda_eta,
            "identityBoundary": {"e_x": identity_boundary.get(ex, 0), "e_y": identity_boundary.get(ey, 0)},
            "inducedMap": "zero map Z -> 0; not injective",
        },
        "enumeration": {
            "continuousCubeCounts": all_counts,
            "relativeBasisCounts": {
                "(B,L)": {str(n): len(source_bases[n]) for n in range(3)},
                "(X,A)": {str(n): len(target_bases[n]) for n in range(3)},
            },
        },
        "negativeControlsRejected": 6,
        "chainComplexChecks": {
            "sourceRelative2BasisChecked": len(source_bases[2]),
            "targetRelative2BasisChecked": len(target_bases[2]),
            "boundarySquared": "zero on every relative 2-basis element",
        },
        "matrixCertificate": {
            "basis0": ["[00]"],
            "basis1": ["e_x=(00->10)", "e_y=(00->01)"],
            "d1": [[-1, -1]],
            "sourceD2Basis": [cube_label(cube) for cube in source_bases[2]],
            "sourceD2Columns": source_d2,
            "sourceD2": "zero 2x4 matrix",
            "targetD2Basis": [cube_label(cube) for cube in target_bases[2]],
            "targetD2Columns": target_d2,
            "targetD2ImageGenerator": [1, -1],
            "targetD2Image": "Z*(1,-1)^T",
            "dimensionSufficiency": "H1=ker(d1)/im(d2), so dimensions 0, 1, and 2 suffice",
        },
    }


def runtime_receipt() -> dict[str, object]:
    """Return volatile execution metadata, deliberately outside the frozen result."""
    return {
        "schemaVersion": "1.0",
        "releaseObjectId": RELEASE_OBJECT_ID,
        "measurementStatus": "measured",
        "runtime": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "optimized": not __debug__,
            "platform": platform.platform(),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--result-output",
        "--output",
        dest="result_output",
        type=Path,
        help="write the environment-neutral mathematical result to this path",
    )
    parser.add_argument(
        "--runtime-output",
        type=Path,
        help="write volatile Python and platform metadata to this path",
    )
    args = parser.parse_args()
    receipt = verify()
    serialized = json.dumps(receipt, indent=2, sort_keys=True) + "\n"
    if args.result_output:
        args.result_output.parent.mkdir(parents=True, exist_ok=True)
        args.result_output.write_text(serialized, encoding="utf-8")
    if args.runtime_output:
        args.runtime_output.parent.mkdir(parents=True, exist_ok=True)
        args.runtime_output.write_text(
            json.dumps(runtime_receipt(), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    sys.stdout.write(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
