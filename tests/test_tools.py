"""Tests for tool implementations using an auto-approving gate."""

from devmate.config import Config
from devmate.permissions import Decision, PermissionGate, PermissionRequest
from devmate import tools


def make_gate(tmp_path, decision=Decision.ALLOW):
    cfg = Config()
    cfg.allowed_roots = [str(tmp_path)]
    gate = PermissionGate(cfg, ask=lambda req: decision)
    return gate


def test_read_file_roundtrip(tmp_path):
    f = tmp_path / "hello.txt"
    f.write_text("line1\nline2\n", encoding="utf-8")
    gate = make_gate(tmp_path)
    result = tools.read_file(gate, str(f))
    assert "line1" in result


def test_read_file_denied(tmp_path):
    f = tmp_path / "secret.txt"
    f.write_text("x", encoding="utf-8")
    gate = make_gate(tmp_path, Decision.DENY)
    # Inside allowed root reads are free; use a path outside instead.
    outside = tmp_path.parent / "elsewhere.txt"
    outside.write_text("x", encoding="utf-8")
    result = tools.read_file(gate, str(outside))
    assert result.startswith("Permission denied")


def test_read_missing_file(tmp_path):
    gate = make_gate(tmp_path)
    result = tools.read_file(gate, str(tmp_path / "nope.txt"))
    assert "Error" in result


def test_write_file_creates(tmp_path):
    gate = make_gate(tmp_path)
    result = tools.write_file(gate, str(tmp_path / "new" / "f.txt"), "hello")
    assert "Wrote 5 chars" in result
    assert (tmp_path / "new" / "f.txt").read_text() == "hello"


def test_write_file_denied_leaves_nothing(tmp_path):
    gate = make_gate(tmp_path, Decision.DENY)
    tools.write_file(gate, str(tmp_path / "f.txt"), "hello")
    assert not (tmp_path / "f.txt").exists()


def test_write_overwrite_makes_backup(tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("original", encoding="utf-8")
    gate = make_gate(tmp_path)
    tools.write_file(gate, str(f), "replaced")
    assert f.read_text() == "replaced"
    assert (tmp_path / "f.txt.bak").read_text() == "original"


def test_edit_file_single_match(tmp_path):
    f = tmp_path / "code.py"
    f.write_text("a = 1\nb = 2\n", encoding="utf-8")
    gate = make_gate(tmp_path)
    result = tools.edit_file(gate, str(f), "a = 1", "a = 10")
    assert "1 replacement" in result
    assert f.read_text() == "a = 10\nb = 2\n"


def test_edit_file_ambiguous_requires_replace_all(tmp_path):
    f = tmp_path / "dup.txt"
    f.write_text("x\nx\n", encoding="utf-8")
    gate = make_gate(tmp_path)
    result = tools.edit_file(gate, str(f), "x", "y")
    assert "appears 2 times" in result
    result = tools.edit_file(gate, str(f), "x", "y", replace_all=True)
    assert f.read_text() == "y\ny\n"


def test_edit_file_old_text_missing(tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("abc", encoding="utf-8")
    gate = make_gate(tmp_path)
    result = tools.edit_file(gate, str(f), "zzz", "yyy")
    assert "not found" in result


def test_run_command_denied(tmp_path):
    gate = make_gate(tmp_path, Decision.DENY)
    result = tools.run_command(gate, "echo hi")
    assert result.startswith("Permission denied")


def test_run_command_echo(tmp_path):
    gate = make_gate(tmp_path, Decision.ALLOW)
    result = tools.run_command(gate, "echo devmate-test")
    assert "devmate-test" in result
    assert "exit code: 0" in result


def test_list_dir_lists_files(tmp_path):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    gate = make_gate(tmp_path)
    result = tools.list_dir(gate, str(tmp_path))
    assert "a.txt" in result and "sub" in result


def test_search_files_finds_pattern(tmp_path):
    (tmp_path / "x.py").write_text("", encoding="utf-8")
    (tmp_path / "y.tf").write_text("", encoding="utf-8")
    gate = make_gate(tmp_path)
    result = tools.search_files(gate, "*.py", str(tmp_path))
    assert "x.py" in result
    assert "y.tf" not in result


def test_execute_unknown_tool(tmp_path):
    gate = make_gate(tmp_path)
    result = tools.execute(gate, "nope", {})
    assert "unknown tool" in result
