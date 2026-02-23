"""DiffBot Isaac Sim project - parameter loader."""

import yaml
from pathlib import Path


def load_robot_params(config_path: str = None) -> dict:
    """Load robot parameters from YAML config file."""
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "robot_params.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)
