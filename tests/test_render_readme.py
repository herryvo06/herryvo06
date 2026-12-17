from datetime import datetime, timezone

from lake.gold import build_gold
from lake.render_readme import render_readme
from lake.silver import build_silver


def test_readme_uses_gold_numbers_and_canonical_links(cfg):
    g = build_gold(build_silver(cfg), cfg, now=datetime(2026, 11, 29, 6, tzinfo=timezone.utc))
    text = render_readme(g, cfg).read_text()
    assert f"| Commits | {g['totals']['commits']} |" in text
    assert "https://github.com/herryvo06/herryvo06/issues/new?template=bait.yml" in text
    assert "https://www.linkedin.com/in/herryvo/" in text
    assert "mailto:syquocuyvo@gmail.com" in text
    assert "secret-project" not in text
    assert "{{" not in text
    assert "Stars earned" not in text                     # the portfolio never shows stars
    assert "https://herryvo06.github.io" in text
