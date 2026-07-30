"""Exception types shared by every storyboard_kit module and CLI."""

from __future__ import annotations


class ContractError(ValueError):
    """A storyboard contract is invalid or cannot be normalized."""


class UsageError(ContractError):
    """The command line was used incorrectly (bad flags, missing configuration)."""
