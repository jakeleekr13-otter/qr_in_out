from qr_in_out import cli
from qr_in_out.cli import _ensure_secret_key


def test_ensure_secret_key_creates_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("QR_SECRET_KEY", raising=False)
    env_file = tmp_path / ".env"
    _ensure_secret_key(env_file)

    assert env_file.exists()
    content = env_file.read_text(encoding="utf-8")
    assert "QR_SECRET_KEY=" in content
    key_val = [line.split("=", 1)[1] for line in content.splitlines() if line.startswith("QR_SECRET_KEY=")][0]
    assert len(key_val) == 64


def test_ensure_secret_key_preserves_existing_valid_key(tmp_path, monkeypatch):
    monkeypatch.delenv("QR_SECRET_KEY", raising=False)
    env_file = tmp_path / ".env"
    existing = "QR_SECRET_KEY=" + ("x" * 64) + "\n"
    env_file.write_text(existing, encoding="utf-8")

    _ensure_secret_key(env_file)
    assert env_file.read_text(encoding="utf-8") == existing


def test_main_passes_env_file_secret_to_streamlit(tmp_path, monkeypatch):
    # Recorded first so that monkeypatch restores the variable afterwards.
    monkeypatch.setenv("QR_SECRET_KEY", "")
    monkeypatch.delenv("QR_SECRET_KEY")
    monkeypatch.chdir(tmp_path)
    passed = {}

    def fake_call(cmd, env):
        passed.update(env)
        return 0

    monkeypatch.setattr(cli.subprocess, "call", fake_call)
    assert cli.main([]) == 0
    assert len(passed["QR_SECRET_KEY"]) == 64
