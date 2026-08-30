#!/usr/bin/env python3
"""Unit and semantic mutation tests for the exact cubical verifier."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import verify_counterexample as vc


class CounterexampleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.j = vc.j_plus()
        self.x = vc.inductive_product(self.j, self.j, "X")
        self.p00, self.p01, self.p10, self.p11 = (0, 0), (0, 1), (1, 0), (1, 1)
        self.a = frozenset({self.p10, self.p01, self.p11})
        self.b = frozenset({self.p00, self.p10, self.p01})

    def test_full_receipt_passes(self) -> None:
        self.assertEqual(vc.verify()["status"], "PASS")

    def test_damaged_cover_is_rejected(self) -> None:
        damaged_a = frozenset({self.p01, self.p11})
        self.assertFalse(vc.interior_cover(self.x, (damaged_a, self.b)))

    def test_categorical_product_mutation_is_rejected(self) -> None:
        product = vc.categorical_product(self.j, self.j, "cartesian")
        self.assertFalse(vc.interior_cover(product, (self.a, self.b)))

    def test_reversed_interval_mutation_is_rejected(self) -> None:
        jm = vc.j_minus()
        reversed_edges = set(vc.all_cubes(self.x, 1, jm))
        self.assertNotIn((self.p00, self.p10), reversed_edges)
        self.assertNotIn((self.p00, self.p01), reversed_edges)

    def test_wrong_cycle_is_not_a_cycle(self) -> None:
        l = self.a & self.b
        b_space = self.x.subspace(self.b, "B")
        basis0 = vc.relative_basis(b_space, l, 0, self.j)
        ex = (self.p00, self.p10)
        ey = (self.p00, self.p01)
        wrong = {ex: 1, ey: 1}
        self.assertNotEqual(vc.chain_boundary(wrong, 1, basis0, l), {})

    def test_identity_square_fills_eta(self) -> None:
        basis1 = vc.relative_basis(self.x, self.a, 1, self.j)
        square = (self.p00, self.p01, self.p10, self.p11)
        ex = (self.p00, self.p10)
        ey = (self.p00, self.p01)
        self.assertEqual(vc.signed_boundary(square, 2, basis1, self.a), {ex: 1, ey: -1})

    def test_degeneracy_normalization_mutation_is_rejected(self) -> None:
        l = self.a & self.b
        b_space = self.x.subspace(self.b, "B")
        constant_edge = (self.p00, self.p00)
        unnormalized = [
            cube
            for cube in vc.all_cubes(b_space, 1, self.j)
            if not set(cube) <= set(l)
        ]
        normalized = vc.relative_basis(b_space, l, 1, self.j)
        self.assertIn(constant_edge, unnormalized)
        self.assertNotIn(constant_edge, normalized)

    def test_unsigned_face_mutation_is_rejected(self) -> None:
        square = (self.p00, self.p01, self.p10, self.p11)
        ex = (self.p00, self.p10)
        ey = (self.p00, self.p01)
        unsigned: dict[tuple[tuple[int, int], ...], int] = {}
        for coordinate in range(2):
            for endpoint in (0, 1):
                boundary_face = vc.face(square, 2, coordinate, endpoint)
                if vc.is_degenerate(boundary_face, 1) or set(boundary_face) <= set(self.a):
                    continue
                unsigned[boundary_face] = unsigned.get(boundary_face, 0) + 1
        self.assertNotEqual(unsigned, {ex: 1, ey: -1})

    def test_relative_boundary_squares_to_zero(self) -> None:
        l = self.a & self.b
        for ambient, relative_subspace in (
            (self.x.subspace(self.b, "B"), l),
            (self.x, self.a),
        ):
            bases = {
                dimension: vc.relative_basis(
                    ambient, relative_subspace, dimension, self.j
                )
                for dimension in range(3)
            }
            for square in bases[2]:
                first = vc.signed_boundary(
                    square, 2, bases[1], relative_subspace
                )
                self.assertEqual(
                    vc.chain_boundary(first, 1, bases[0], relative_subspace), {}
                )


if __name__ == "__main__":
    unittest.main()
