"""Errors raised by generated-data certification."""

from __future__ import annotations


class CertificationError(RuntimeError):
    """Raised when a generated problem fails the configured certification gate."""


class CertificationPolicyError(ValueError):
    """Raised when a certification policy is malformed."""

