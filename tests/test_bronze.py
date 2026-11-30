import json
from datetime import date

from lake.bronze import prune_bronze, redact_private
from lake.config import Config


def test_redact_private_blanks_names_only_for_private():
    resp = json.loads(open("tests/fixtures/repos.json").read())["response"]
    redact_private(resp)
    nodes = resp["data"]["user"]["repositories"]["nodes"]
    assert [n["name"] is None for n in nodes] == [False, False, False, False, True, True, False]
    assert "secret-project" not in json.dumps(resp)


def test_prune_keeps_14_days(tmp_path):
    cfg = Config(root=tmp_path, today=date(2026, 11, 29))
    for d in ["2026-11-29", "2026-11-15", "2026-11-14", "2026-10-01"]:
        (tmp_path / "bronze" / d).mkdir(parents=True)
    (tmp_path / "bronze" / ".gitkeep").write_text("")
    removed = prune_bronze(cfg, 14)
    assert sorted(p.name for p in removed) == ["2026-10-01", "2026-11-14"]
    assert (tmp_path / "bronze" / "2026-11-15").exists()
    assert (tmp_path / "bronze" / ".gitkeep").exists()
