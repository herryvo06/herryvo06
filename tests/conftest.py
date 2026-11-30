import shutil
from datetime import date
from pathlib import Path

import pytest

from lake.config import Config

FIXTURES = Path(__file__).parent / "fixtures"
TODAY = date(2026, 11, 29)


@pytest.fixture
def cfg(tmp_path):
    bronze = tmp_path / "bronze" / TODAY.isoformat()
    bronze.mkdir(parents=True)
    for f in FIXTURES.glob("*.json"):
        shutil.copy(f, bronze / f.name)
    return Config(root=tmp_path, today=TODAY)
