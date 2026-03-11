"""I/O utilities for loading anomaly scores and saving results."""

import json
import pathlib


def load_scores_from_json(path):
    path = pathlib.Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Score file not found: {path}")
    with open(path, "r") as f:
        data = json.load(f)
    if "studies" not in data:
        raise ValueError("JSON must contain a 'studies' key.")
    return data


def save_results_to_json(results, path):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(results, f, indent=2, default=_json_serializer)


def _json_serializer(obj):
    try:
        import numpy as np
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
    except ImportError:
        pass
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")