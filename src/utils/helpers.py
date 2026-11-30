"""Small shared tools: project root, config loading, seeding."""
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml


def get_project_root() -> Path:
    """The repository root (the folder that holds config/)."""
    return Path(__file__).resolve().parents[2]


ROOT = get_project_root()


@lru_cache(maxsize=None)
def load_config(path: str = "config/config.yaml") -> dict:
    """Read config.yaml once and return it as a dict."""
    with open(ROOT / path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve(relative: str) -> Path:
    """Turn a path from config.yaml into an absolute path under the project root."""
    return ROOT / relative


def load_glossary(cfg: dict | None = None) -> dict:
    """Synonym groups: {canonical term: [synonyms]}. Empty dict if the file is missing."""
    cfg = cfg or load_config()
    path = resolve(cfg["paths"]["glossary"])
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
