"""Reconcile through real saved state with a simulated clock and providers."""

import logging
import re

import pytest
from test_syncer import MockDNSProvider, MockProxyProvider, make_instance, make_route

from external_dns.cli import ExternalDNSSyncer, StateStore
from external_dns.deletion import Limits


@pytest.fixture
def clock(monkeypatch):
    now = [1_000_000]
    monkeypatch.setattr("time.time", lambda: now[0])
    return now


def routes(size):
    return [make_route(f"app{i}.example.org") for i in range(size)]


def controller(tmp_path, size=30, **options):
    dns = MockDNSProvider()
    proxy = MockProxyProvider([make_instance("home")], {"home": routes(size)})
    syncer = ExternalDNSSyncer(
        dns_provider=dns,
        proxy_provider=proxy,
        state_store=StateStore(str(tmp_path / "state.json")),
        static_rewrites={},
        exclude_patterns=[],
        **options,
    )
    syncer.sync_once()
    return syncer, dns, proxy


def ledger(syncer):
    return next(iter(syncer.state_store.load()["deletion_guard"].values()))


def test_incident_blocks_full_batch_allows_additions(tmp_path, clock, caplog):
    syncer, dns, proxy = controller(tmp_path, 31)
    proxy._routes_by_instance["home"] = routes(7)
    syncer.sync_once()
    assert ledger(syncer)["metrics"]["blocked"] == 24
    assert "dns_deletion_blocked" in caplog.text
    clock[0] += 7200
    proxy._routes_by_instance["home"].append(make_route("new.example.org"))
    syncer.sync_once()
    assert len(dns.get_records()) == 32
    assert len(syncer.state_store.load()["managed_records"]) == 32
    assert not dns.delete_calls


@pytest.mark.parametrize("mode", ["empty", "failed", "unconfigured"])
def test_bad_discovery_cancels_grace(tmp_path, clock, mode):
    syncer, dns, proxy = controller(tmp_path)
    proxy._routes_by_instance["home"] = routes(29)
    syncer.sync_once()
    clock[0] += 300
    if mode == "empty":
        proxy._routes_by_instance["home"] = []
    elif mode == "failed":
        proxy._failing_instances.add("home")
    else:
        proxy._instances.clear()
    syncer.sync_once()
    assert ledger(syncer)["metrics"]["reason"] == "incomplete_discovery"
    assert ledger(syncer)["pending"] == {}
    clock[0] += 600
    proxy._instances = [make_instance("home")]
    proxy._failing_instances.clear()
    proxy._routes_by_instance["home"] = routes(29)
    syncer.sync_once()
    assert not dns.delete_calls


def test_return_cancels_pending_and_restart_retains_grace(tmp_path, clock):
    syncer, dns, proxy = controller(tmp_path)
    proxy._routes_by_instance["home"] = routes(29)
    syncer.sync_once()
    clock[0] += 120
    proxy._routes_by_instance["home"] = routes(30)
    syncer.sync_once()
    assert ledger(syncer)["pending"] == {}
    proxy._routes_by_instance["home"] = routes(29)
    syncer.sync_once()
    restarted = ExternalDNSSyncer(
        dns_provider=dns,
        proxy_provider=proxy,
        state_store=StateStore(str(tmp_path / "state.json")),
        static_rewrites={},
        exclude_patterns=[],
    )
    clock[0] += 599
    restarted.sync_once()
    assert not dns.delete_calls
    clock[0] += 1
    restarted.sync_once()
    assert [k for k, _ in dns.delete_calls] == ["app29.example.org"]
    assert not ledger(restarted)["pending"]


@pytest.mark.parametrize(
    "size,remaining,reason", [(10, 7, "percent_limit"), (30, 26, "count_limit")]
)
def test_limits_independent(tmp_path, clock, size, remaining, reason):
    syncer, dns, proxy = controller(tmp_path, size)
    proxy._routes_by_instance["home"] = routes(remaining)
    syncer.sync_once()
    assert ledger(syncer)["metrics"]["reason"] == reason
    clock[0] += 600
    syncer.sync_once()
    assert not dns.delete_calls


def test_rolling_budget(tmp_path, clock):
    syncer, dns, proxy = controller(tmp_path, deletion_limits=Limits(grace=0))
    proxy._routes_by_instance["home"] = routes(27)
    syncer.sync_once()
    assert len(dns.delete_calls) == 3
    clock[0] += 600
    proxy._routes_by_instance["home"] = routes(26)
    syncer.sync_once()
    assert len(dns.delete_calls) == 3
    clock[0] += 3000
    syncer.sync_once()
    assert len(dns.delete_calls) == 4


def test_review_is_read_only_and_scoped(tmp_path, clock, caplog):
    syncer, dns, proxy = controller(tmp_path)
    proxy._routes_by_instance["home"] = routes(20)
    before = syncer.state_store.path.read_bytes()
    with caplog.at_level(logging.INFO):
        assert syncer.render_plan_once()
    assert syncer.state_store.path.read_bytes() == before
    assert not dns.delete_calls
    syncer.approval = re.search(r"fingerprint=([0-9a-f]{64})", caplog.text)[1]
    proxy._routes_by_instance["home"] = routes(19)
    syncer.sync_once()
    assert not dns.delete_calls
    proxy._routes_by_instance["home"] = routes(20)
    syncer.sync_once()
    assert syncer.approval_used
    assert {k for k, _ in dns.delete_calls} == {f"app{i}.example.org" for i in range(20, 30)}


def test_exclusions_and_replacements_cannot_bypass_guard(tmp_path, clock):
    syncer, dns, proxy = controller(tmp_path, takeover_existing_records=True)
    syncer.exclude_patterns = [re.compile(r"^app[0-2]\.example\.org$")]
    proxy._routes_by_instance["home"][4] = make_route("app4.example.org", "192.0.2.5")
    syncer.sync_once()
    assert ledger(syncer)["metrics"]["blocked"] == 4
    assert not dns.delete_calls
    assert not dns.update_calls


def test_invalid_limits(monkeypatch):
    monkeypatch.setenv("EXTERNAL_DNS_MAX_DELETE_PERCENT", "101")
    with pytest.raises(ValueError):
        Limits.from_env()


def test_transient_partial_discovery_recovers_without_writes(tmp_path, clock, caplog):
    syncer, dns, proxy = controller(tmp_path)
    dns.add_calls.clear()
    proxy._routes_by_instance["home"] = routes(26)
    syncer.sync_once()
    assert ledger(syncer)["metrics"]["blocked"] == 4
    assert "reason=count_limit candidates=4 managed=30" in caplog.text
    clock[0] += 60
    proxy._routes_by_instance["home"] = routes(30)
    syncer.sync_once()
    assert ledger(syncer)["pending"] == {}
    assert ledger(syncer)["metrics"]["reason"] == ""
    assert not dns.delete_calls and not dns.add_calls and not dns.update_calls


def test_review_never_authorizes_empty_discovery(tmp_path, clock, caplog):
    syncer, dns, proxy = controller(tmp_path)
    proxy._routes_by_instance["home"] = []
    with caplog.at_level(logging.INFO):
        syncer.render_plan_once()
    syncer.approval = re.search(r"fingerprint=([0-9a-f]{64})", caplog.text)[1]
    syncer.sync_once()
    assert not dns.delete_calls and not syncer.approval_used
    assert ledger(syncer)["metrics"]["reason"] == "incomplete_discovery"


def test_watch_mode_rejects_approval_before_connecting(monkeypatch):
    from external_dns import cli

    monkeypatch.setenv("EXTERNAL_DNS_APPROVE_DELETIONS", "a" * 64)
    monkeypatch.setattr(
        cli, "load_settings_from_yaml", lambda _: cli.RuntimeSettings(sync_mode="watch")
    )
    with pytest.raises(SystemExit, match="SYNC_MODE=once"):
        cli.main()


def test_foreign_answers_are_excluded_from_the_deletion_budget(tmp_path, clock):
    syncer, dns, proxy = controller(tmp_path, size=5)
    dns._records["foreign.example.org"] = "192.0.2.8"
    proxy._routes_by_instance["home"] = routes(4)
    syncer.sync_once()
    assert ledger(syncer)["metrics"]["managed"] == 5
    assert ledger(syncer)["metrics"]["candidates"] == 1
    clock[0] += 600
    syncer.sync_once()
    assert [k for k, _ in dns.delete_calls] == ["app4.example.org"]
    assert dns._records["foreign.example.org"] == "192.0.2.8"
