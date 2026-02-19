"""Configuration loader pour le pipeline NLP."""
import json
import os
from pathlib import Path
import yaml


def load_config(config_path=None):
    if config_path is None:
        config_path = Path(__file__).parent / "pipeline_config.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def get_project_root(cfg):
    return Path(cfg["paths"]["project_root"])


def load_referentiel(cfg):
    path = get_project_root(cfg) / cfg["paths"]["referentiel"]
    with open(path, "r") as f:
        return json.load(f)


def load_mapping(cfg):
    path = get_project_root(cfg) / cfg["paths"]["mapping"]
    with open(path, "r") as f:
        return json.load(f)


def get_output_dir(cfg, theme_key):
    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = get_project_root(cfg) / cfg["paths"]["output_dir"] / theme_key / ts
    out.mkdir(parents=True, exist_ok=True)
    return out


def get_theme_info(mapping, theme_key):
    """Extrait les infos d'un thème depuis le mapping enrichi."""
    theme = mapping["themes"][theme_key]
    all_context_ids = set()
    all_analysis_ids = set()
    citoyens_context_ids = set()
    pros_context_ids = set()

    for q in theme["questions"]:
        all_context_ids.update(q["context_ids"])
        all_analysis_ids.update(q["analysis_ids"])
        if q["public"] == "citoyens":
            citoyens_context_ids.update(q["context_ids"])
        else:
            pros_context_ids.update(q["context_ids"])

    return {
        "name": theme["name"],
        "theme_key": theme_key,
        "questions": theme["questions"],
        "all_context_ids": sorted(all_context_ids),
        "all_analysis_ids": sorted(all_analysis_ids),
        "citoyens_context_ids": sorted(citoyens_context_ids),
        "pros_context_ids": sorted(pros_context_ids),
    }


def get_referentiel_for_theme(referentiel, analysis_ids):
    """Filtre le référentiel pour les analyses d'un thème."""
    return [a for a in referentiel if a["id"] in analysis_ids]
