import json

from lake.run import main


def test_offline_dry_run_end_to_end(cfg):
    code = main(["--root", str(cfg.root), "--today", "2026-11-29", "--skip-fetch"])
    assert code == 0
    assert json.loads((cfg.gold_dir / "github.json").read_text())["schemaVersion"] == 1
    assert (cfg.root / "README.md").exists()


def test_fetch_without_token_fails(cfg, monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert main(["--root", str(cfg.root), "--today", "2026-11-29"]) == 1
