"""Tests for sensitive-path detection."""

from devmate.safety import is_sensitive


def test_env_file_is_sensitive():
    ok, reason = is_sensitive("C:/project/backend/.env")
    assert ok, reason


def test_ssh_dir_is_sensitive():
    ok, reason = is_sensitive("C:/Users/mohan/.ssh/id_rsa")
    assert ok
    assert ".ssh" in reason or "id_rsa" in reason


def test_pem_is_sensitive():
    ok, _ = is_sensitive("/certs/server.pem")
    assert ok


def test_normal_file_is_not_sensitive():
    ok, reason = is_sensitive("C:/Users/mohan/GitHub/devops-lab/README.md")
    assert not ok, reason


def test_secret_named_file_is_sensitive():
    ok, _ = is_sensitive("C:/project/config/secrets.yaml")
    assert ok
