#!/usr/bin/env python3
"""Orchestrateur du pipeline NLP - Fiches Thématiques.

Usage:
    python -m pipeline.run_pipeline --theme 3_acces_soins
    python -m pipeline.run_pipeline --theme 3_acces_soins --steps 1,2,3
    python -m pipeline.run_pipeline --theme 3_acces_soins --db-json extraction_db.json
"""
import argparse
import json
import sys
import os
from pathlib import Path

# Ajouter le parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.config import load_config, get_output_dir
from pipeline.utils import write_manifest, timer


def create_db_query_fn_from_json(json_path):
    """Crée une fonction de requête DB qui lit depuis un fichier JSON pré-extrait."""
    with open(json_path, "r") as f:
        cache = json.load(f)

    def query_fn(sql):
        # Chercher dans le cache par hash simplifié
        key = sql.strip()[:100]
        for k, v in cache.items():
            if k in key or key in k:
                return v
        print(f"  WARN: requête non trouvée dans le cache: {key[:60]}...")
        return []

    return query_fn


def _load_full_verbatims(output_dir, extraction_data):
    """Charge les verbatims complets si disponibles (mode full extraction).

    En mode full, le step 1 sauvegarde les verbatims complets dans un fichier séparé.
    Cette fonction les re-injecte dans extraction_data pour les steps suivants.
    """
    full_path_name = extraction_data.get("verbatims_full_path")
    if not full_path_name:
        return extraction_data

    full_path = Path(output_dir) / full_path_name
    if not full_path.exists():
        return extraction_data

    print(f"  Chargement verbatims complets: {full_path_name}")
    with open(full_path, "r", encoding="utf-8") as f:
        full_verbatims = json.load(f)

    n = sum(len(v) for v in full_verbatims.values())
    print(f"  -> {n} verbatims chargés")

    extraction_data["verbatims_sample"] = full_verbatims
    return extraction_data


def main():
    parser = argparse.ArgumentParser(description="Pipeline NLP - Fiches Thématiques")
    parser.add_argument("--theme", required=True, help="Clé thématique (ex: 3_acces_soins)")
    parser.add_argument("--steps", default="1,2,3,4,5", help="Étapes à exécuter (1-5, séparées par virgules)")
    parser.add_argument("--config", default=None, help="Chemin vers le fichier de config YAML")
    parser.add_argument("--db-json", default=None, help="Fichier JSON avec les données DB pré-extraites")
    parser.add_argument("--output-dir", default=None, help="Répertoire de sortie (override auto)")
    parser.add_argument("--full", action="store_true",
                        help="Mode extraction exhaustive : extrait TOUS les verbatims de la thématique")
    parser.add_argument("--verbatims-json", default=None,
                        help="Fichier JSON de verbatims pré-extraits (format: {citoyens: [...], professionnels: [...]})")
    args = parser.parse_args()

    cfg = load_config(args.config)
    steps = [int(s.strip()) for s in args.steps.split(",")]

    if args.output_dir:
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = get_output_dir(cfg, args.theme)

    mode_label = "EXHAUSTIF" if args.full else "STANDARD"
    print(f"\n{'#'*60}")
    print(f"  Pipeline NLP — Fiches Thématiques ({mode_label})")
    print(f"  Thème: {args.theme}")
    print(f"  Étapes: {steps}")
    print(f"  Output: {output_dir}")
    if args.full:
        print(f"  Mode: EXTRACTION EXHAUSTIVE de tous les verbatims")
    if args.verbatims_json:
        print(f"  Verbatims pré-extraits: {args.verbatims_json}")
    print(f"{'#'*60}")

    # DB query function
    db_query_fn = None
    if args.db_json:
        db_query_fn = create_db_query_fn_from_json(args.db_json)

    artefacts = []
    steps_completed = []
    extraction_data = None

    # STEP 1 — Extraction
    if 1 in steps:
        from pipeline.step1_extraction import run as run_extraction
        extraction_data = run_extraction(
            cfg, args.theme, output_dir, db_query_fn,
            full_extraction=args.full
        )
        artefacts.append("01_extraction.json")
        steps_completed.append("extraction")

    # Charger extraction si on ne l'a pas exécutée
    if extraction_data is None:
        ext_path = output_dir / "01_extraction.json"
        if ext_path.exists():
            with open(ext_path) as f:
                extraction_data = json.load(f)
            # Recharger les verbatims complets si en mode full
            extraction_data = _load_full_verbatims(output_dir, extraction_data)
        else:
            print("ERREUR: 01_extraction.json introuvable. Exécuter step 1 d'abord.")
            sys.exit(1)

    # Injection de verbatims pré-extraits (ex: depuis extract_verbatims_acces_soins.py)
    if args.verbatims_json:
        print(f"\n  Injection de verbatims depuis {args.verbatims_json}...")
        with open(args.verbatims_json, "r", encoding="utf-8") as f:
            injected = json.load(f)

        # Format attendu : {citoyens: [...], professionnels: [...]}
        # ou liste plate [{id, value_text, context_id}, ...]
        if isinstance(injected, list):
            # Liste plate — splitter par context_id
            db_cfg = cfg.get("database", {})
            cit_range = db_cfg.get("context_ids_citoyens_range", [344, 397])
            pro_range = db_cfg.get("context_ids_pros_range", [398, 440])
            citoyens = [v for v in injected if cit_range[0] <= int(v.get("context_id", 0)) <= cit_range[1]]
            pros = [v for v in injected if pro_range[0] <= int(v.get("context_id", 0)) <= pro_range[1]]
            extraction_data["verbatims_sample"] = {
                "citoyens": citoyens,
                "professionnels": pros,
            }
        else:
            extraction_data["verbatims_sample"] = injected

        n = sum(len(v) for v in extraction_data["verbatims_sample"].values())
        print(f"  -> {n} verbatims injectés")

    # STEP 2 — Statistics (TF-IDF + Enjeux)
    if 2 in steps:
        from pipeline.step2_statistics import run as run_statistics
        run_statistics(cfg, args.theme, output_dir, extraction_data)
        artefacts.append("02_statistics.json")
        steps_completed.append("statistics")

    # STEP 3 — Cross-segment (Chi²)
    if 3 in steps:
        from pipeline.step3_cross_segment import run as run_cross
        run_cross(cfg, args.theme, output_dir, extraction_data, db_query_fn)
        artefacts.append("03_cross_segment.json")
        steps_completed.append("cross_segment")

    # STEP 4 — Tonality
    if 4 in steps:
        from pipeline.step4_tonality import run as run_tonality
        run_tonality(cfg, args.theme, output_dir, extraction_data)
        artefacts.append("04_tonality.json")
        steps_completed.append("tonality")

    # STEP 5 — Verbatim Selection
    if 5 in steps:
        from pipeline.step5_verbatim_selection import run as run_verbatim
        run_verbatim(cfg, args.theme, output_dir, extraction_data)
        artefacts.append("05_verbatim_selection.json")
        steps_completed.append("verbatim_selection")

    # MANIFEST
    from pipeline.config import load_mapping, get_theme_info
    mapping = load_mapping(cfg)
    theme_info = get_theme_info(mapping, args.theme)
    write_manifest(output_dir, args.theme, theme_info["name"], steps_completed, artefacts)

    print(f"\n{'#'*60}")
    print(f"  Pipeline terminé !")
    print(f"  Artefacts: {artefacts}")
    print(f"  Output: {output_dir}")
    print(f"{'#'*60}\n")


if __name__ == "__main__":
    main()
