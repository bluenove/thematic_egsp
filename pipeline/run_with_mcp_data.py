#!/usr/bin/env python3
"""Script autonome pour exécuter le pipeline avec les données pré-extraites via MCP.

Usage:
    /tmp/pipeline_nlp_venv/bin/python pipeline/run_with_mcp_data.py --theme 3_acces_soins
"""
import argparse
import json
import sys
import os
from pathlib import Path
from datetime import datetime

# Ajouter le parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.config import load_config, get_theme_info, load_mapping, load_referentiel, get_referentiel_for_theme
from pipeline.utils import save_artefact, write_manifest, timer


def main():
    parser = argparse.ArgumentParser(description="Pipeline NLP avec données MCP pré-extraites")
    parser.add_argument("--theme", required=True)
    parser.add_argument("--steps", default="1,2,4,5", help="Steps: 1=extraction, 2=stats, 3=chi2(needs db_data), 4=tonality, 5=verbatim")
    parser.add_argument("--db-data", default=None, help="JSON with pre-extracted DB data")
    parser.add_argument("--skip-tonality", action="store_true", help="Skip step 4 (slow)")
    args = parser.parse_args()

    cfg = load_config()
    steps = [int(s.strip()) for s in args.steps.split(",")]
    if args.skip_tonality and 4 in steps:
        steps.remove(4)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(cfg["paths"]["project_root"]) / "output" / args.theme / ts
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n{'#'*60}")
    print(f"  Pipeline NLP — Fiches Thématiques")
    print(f"  Theme: {args.theme}")
    print(f"  Steps: {steps}")
    print(f"  Output: {output_dir}")
    print(f"{'#'*60}")

    # Load DB data if provided
    db_data = None
    if args.db_data and Path(args.db_data).exists():
        with open(args.db_data) as f:
            db_data = json.load(f)

    artefacts = []
    steps_completed = []

    # STEP 1 — Extraction
    if 1 in steps:
        from pipeline.step1_extraction import run as run_extraction
        # Create a db_query_fn from pre-extracted data
        db_query_fn = None
        if db_data:
            def db_query_fn(sql):
                # Match by key patterns
                sql_lower = sql.strip().lower()
                if "semantickeyword" in sql_lower:
                    return db_data.get("keywords", [])
                elif "context_id in (361" in sql_lower or "context_id in (396" in sql_lower or ("citoyens" in sql_lower and "formatteddata" in sql_lower):
                    return db_data.get("verbatims_citoyens", [])
                elif "context_id in (439" in sql_lower or ("professionnels" in sql_lower and "formatteddata" in sql_lower):
                    return db_data.get("verbatims_pros", [])
                elif "cross_segment" in sql_lower or "semanticgroup_validated" in sql_lower:
                    return db_data.get("cross_segment", [])
                return []

        extraction_data = run_extraction(cfg, args.theme, output_dir, db_query_fn)
        artefacts.append("01_extraction.json")
        steps_completed.append("extraction")
    else:
        # Try to load from output
        ext_path = output_dir / "01_extraction.json"
        if ext_path.exists():
            with open(ext_path) as f:
                extraction_data = json.load(f)
        else:
            print("ERROR: Need step 1 first")
            sys.exit(1)

    # STEP 2 — Statistics
    if 2 in steps:
        from pipeline.step2_statistics import run as run_statistics
        run_statistics(cfg, args.theme, output_dir, extraction_data)
        artefacts.append("02_statistics.json")
        steps_completed.append("statistics")

    # STEP 3 — Cross-segment (needs DB data)
    if 3 in steps:
        from pipeline.step3_cross_segment import run as run_cross
        if db_data and "cross_segment" in db_data:
            def db_query_fn_cross(sql):
                return db_data.get("cross_segment", [])
            run_cross(cfg, args.theme, output_dir, extraction_data, db_query_fn_cross)
        else:
            run_cross(cfg, args.theme, output_dir, extraction_data, None)
        artefacts.append("03_cross_segment.json")
        steps_completed.append("cross_segment")

    # STEP 4 — Tonality (slow)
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
