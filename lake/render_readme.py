"""Gold -> README.md via templates/README.md.j2."""
from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from lake.config import Config
from lake.gold import validate_gold


class _Attr(dict):
    """dict with attribute access so the template can say g.totals.commits."""

    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError as e:
            raise AttributeError(k) from e


def _wrap(o):
    if isinstance(o, dict):
        return _Attr({k: _wrap(v) for k, v in o.items()})
    if isinstance(o, list):
        return [_wrap(v) for v in o]
    return o


def render_readme(gold: dict, cfg: Config, out: Path | None = None) -> Path:
    validate_gold(gold)
    env = Environment(loader=FileSystemLoader(cfg.template_dir), undefined=StrictUndefined,
                      keep_trailing_newline=True, trim_blocks=True, lstrip_blocks=True,
                      autoescape=False)
    text = env.get_template("README.md.j2").render(g=_wrap(gold))
    out = out or cfg.root / "README.md"
    out.write_text(text)
    return out


def render_from_file(cfg: Config) -> Path:
    return render_readme(json.loads((cfg.gold_dir / "github.json").read_text()), cfg)
