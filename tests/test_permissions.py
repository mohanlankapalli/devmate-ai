"""Tests for the permission gate: free reads inside roots, asks elsewhere."""

from devmate.config import Config
from devmate.permissions import Decision, PermissionGate, PermissionRequest


def make_gate(tmp_path, decision):
    cfg = Config()
    cfg.allowed_roots = [str(tmp_path)]
    calls = []

    def ask(req: PermissionRequest) -> Decision:
        calls.append(req)
        return decision

    gate = PermissionGate(cfg, ask=ask)
    return gate, calls


def test_read_inside_root_allowed_without_asking(tmp_path):
    gate, calls = make_gate(tmp_path, Decision.DENY)
    assert gate.check_read(str(tmp_path / "src" / "main.py")) is True
    assert calls == []  # never asked — inside allowed root


def test_read_outside_root_denied(tmp_path, monkeypatch, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside")
    gate, calls = make_gate(tmp_path, Decision.DENY)
    assert gate.check_read(str(outside / "x.txt")) is False
    assert len(calls) == 1  # asked, user said no


def test_read_outside_root_approved_grants_session(tmp_path_factory):
    inside = tmp_path_factory.mktemp("inside")
    outside = tmp_path_factory.mktemp("outside")
    cfg = Config()
    cfg.allowed_roots = [str(inside)]

    def ask(req):
        return Decision.ALLOW

    gate = PermissionGate(cfg, ask=ask)
    assert gate.check_read(str(outside / "a.txt")) is True
    # After granting, further reads under that root are free.
    assert gate.check_read(str(outside / "b.txt")) is True


def test_sensitive_read_inside_root_still_asks(tmp_path):
    gate, calls = make_gate(tmp_path, Decision.DENY)
    secret = tmp_path / "backend" / ".env"
    secret.parent.mkdir(parents=True, exist_ok=True)
    secret.write_text("KEY=1")
    assert gate.check_read(str(secret)) is False
    assert len(calls) == 1
    assert calls[0].sensitive is True


def test_write_always_asks(tmp_path):
    gate, calls = make_gate(tmp_path, Decision.DENY)
    assert gate.check_write(str(tmp_path / "f.txt"), "content") is False
    assert calls[0].action == "write"
    assert calls[0].detail == "content"
