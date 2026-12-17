import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from lake.gold import build_gold
from lake.render_card import render_card, render_card_svg
from lake.silver import build_silver


def _gold(cfg):
    return build_gold(build_silver(cfg), cfg, now=datetime(2026, 11, 29, 6, tzinfo=timezone.utc))


def test_card_is_valid_svg_with_gold_numbers(cfg):
    g = _gold(cfg)
    out = render_card(g, cfg)
    root = ET.parse(out).getroot()
    assert root.tag.endswith("svg")
    text = out.read_text()
    assert f">{g['totals']['contributions']}<" in text
    bars = [d for d in g["calendar"] if d["count"] > 0]
    assert text.count("contribution on ") + text.count("contributions on ") >= len(bars)
    assert "secret-project" not in text and "{" not in text.split("<style>")[0]


def test_card_survives_a_year_with_no_activity(cfg):
    g = _gold(cfg)
    for d in g["calendar"]:
        d["count"] = 0
    ET.fromstring(render_card_svg(g))
