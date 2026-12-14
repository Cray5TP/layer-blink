import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from layer_blink import Rig, example  # noqa: E402

SIZE = 512


@pytest.fixture(scope="session")
def layers():
    return example.build(SIZE)


@pytest.fixture(scope="session")
def rig(layers):
    return Rig(layers)
