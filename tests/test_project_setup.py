
from pathlib import Path
import tomllib

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_project_configuration_exists():
    config_path = PROJECT_ROOT / "pyproject.toml"

    assert config_path.exists(), "pyproject.toml is missing"


def test_project_metadata():
    config_path = PROJECT_ROOT / "pyproject.toml"

    with config_path.open("rb") as file:
        config = tomllib.load(file)

    assert config["project"]["name"] == "singularity-quant-trading-system"
    assert config["project"]["requires-python"] == ">=3.11"
