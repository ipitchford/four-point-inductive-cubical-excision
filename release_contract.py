#!/usr/bin/env python3
"""Single source of truth for the immutable candidate release object."""

from __future__ import annotations

RELEASE_OBJECT_ID = "ep-research:four-point-inductive-cubical-excision:v0.2.0-candidate"
VERSION = "0.2.0-candidate"
TAG = "v0.2.0-candidate"
TITLE = "A four-point failure of (J_+, boxdot)-cubical excision"
PDF_NAME = "four-point-inductive-cubical-excision-paper.pdf"

REQUIRED_FILES = frozenset(
    {
        ".github/workflows/replay.yml",
        ".gitignore",
        ".zenodo.json",
        "AI_INDEX.md",
        "ASSURANCE.md",
        "CITATION.cff",
        "CITATION_AUDIT.md",
        "CLAIMS.json",
        "EDITORIAL_DECISION.md",
        "ENVIRONMENT.txt",
        "FAST_GATE_RECEIPT.json",
        "GATE_PLAN.json",
        "IMPLEMENTATION_COVERAGE.md",
        "LICENSE",
        "LICENSE-CODE",
        "LICENSES.md",
        "MANIFEST.sha256",
        "NOVELTY_REPORT.md",
        "PROVENANCE.md",
        "PUBLIC_DOMAIN.md",
        "README.md",
        "RELEASE_GATE_RECEIPT.json",
        "REPLAY_RECEIPT.json",
        "REPLAY_RECEIPT.md",
        "RESEARCH_METRICS.json",
        "REVIEW_RESPONSE.md",
        "SOURCE_CORRESPONDENCE.md",
        "SOURCES.md",
        "STATUS.md",
        "build_paper.sh",
        PDF_NAME,
        "freeze_manifest.py",
        "novelty/search-log.json",
        "novelty/target.yaml",
        "paper.md",
        "paper.tex",
        "package_inventory.py",
        "promote_gate_receipt.py",
        "references.bib",
        "release_contract.py",
        "requirements.txt",
        "reviews/SYNTHESIS.md",
        "reviews/applications-specialist.md",
        "reviews/devils-advocate.md",
        "reviews/domain-specialist.md",
        "reviews/editor-in-chief.md",
        "reviews/methodology-specialist.md",
        "run_all.sh",
        "source_snapshot.json",
        "tests/test_audit.py",
        "tests/test_mutations.py",
        "verify_concordance.py",
        "verify_counterexample.mjs",
        "verify_counterexample.py",
        "verify_generated.py",
        "verify_package.py",
    }
)

# The manifest cannot contain itself. The terminal release receipt attests to
# the manifest hash, so it is deliberately the second-layer sidecar.
MANIFESTED_FILES = REQUIRED_FILES - {
    "FAST_GATE_RECEIPT.json",
    "MANIFEST.sha256",
    "RELEASE_GATE_RECEIPT.json",
}
