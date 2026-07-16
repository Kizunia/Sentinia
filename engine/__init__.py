"""Sentinia engine — all system logic, reusable by every client.

Layer order (dependencies point downward only; CI-enforced by import-linter):

    client -> pipelines -> services -> interfaces -> implementations -> external

See docs/engineering/00-project-structure.md.
"""
