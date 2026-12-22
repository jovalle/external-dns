"""Bound DNS removals per provider, including across restarts and config reloads."""

import hashlib
import json
import os
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Limits:
    count: int = 3
    percent: int = 20
    grace: int = 600
    window: int = 3600

    def __post_init__(self):
        if self.count < 0 or not 0 <= self.percent <= 100 or self.grace < 0 or self.window <= 0:
            raise ValueError("Invalid external-dns deletion limits")

    @classmethod
    def from_env(cls):
        return cls(
            count=int(os.getenv("EXTERNAL_DNS_MAX_DELETIONS", cls.count)),
            percent=int(os.getenv("EXTERNAL_DNS_MAX_DELETE_PERCENT", cls.percent)),
            grace=int(os.getenv("EXTERNAL_DNS_DELETE_GRACE_SECONDS", cls.grace)),
            window=int(os.getenv("EXTERNAL_DNS_DELETE_WINDOW_SECONDS", cls.window)),
        )


@dataclass(frozen=True)
class Decision:
    allowed: set[tuple[str, str]]
    reason: str
    fingerprint: str


def evaluate(
    ledger: dict[str, Any],
    *,
    target: str,
    missing: set[tuple[str, str]],
    replacements: set[tuple[str, str]],
    desired: dict[str, str],
    owned: int,
    healthy: bool,
    limits: Limits,
    now: int,
    approval: str = "",
) -> Decision:
    """Plan the entire batch before any writes. Never advance grace on a blind poll."""
    batch = missing | replacements
    review = [target, sorted(batch), sorted(desired.items())]
    fingerprint = hashlib.sha256(json.dumps(review).encode()).hexdigest()
    history = [t for t in ledger.get("deleted", []) if t > now - limits.window]
    ledger["deleted"] = history
    previous = ledger.get("pending", {})
    pending = {}
    ready = set(replacements)
    if healthy:
        for key, value in missing:
            pair = json.dumps([key, value])
            since = min(previous.get(pair, now), now)
            pending[pair] = since
            if now - since >= limits.grace:
                ready.add((key, value))
    ledger["pending"] = pending

    total = len(history) + len(batch)
    reason = ""
    if not healthy:
        reason = "incomplete_discovery"
    elif approval and approval != fingerprint:
        reason = "approval_mismatch"
    elif batch and approval == fingerprint:
        ready = batch
    elif batch and total > limits.count:
        reason = "count_limit"
    elif batch and total * 100 > (owned + len(history)) * limits.percent:
        reason = "percent_limit"
    if reason:
        ready = set()
    ledger["metrics"] = {
        "observed_at": now,
        "managed": owned,
        "candidates": len(batch),
        "pending": len(pending),
        "blocked": len(batch) if reason else 0,
        "reason": reason,
    }
    return Decision(ready, reason, fingerprint)
