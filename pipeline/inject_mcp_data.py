#!/usr/bin/env python3
"""Injecte les données MCP pré-extraites dans le fichier d'extraction du pipeline.

Usage:
    /tmp/pipeline_nlp_venv/bin/python pipeline/inject_mcp_data.py \
        --extraction output/3_acces_soins/LATEST/01_extraction.json \
        --db-data output/3_acces_soins/db_extracted.json
"""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--extraction", required=True)
    parser.add_argument("--db-data", required=True)
    args = parser.parse_args()

    with open(args.extraction) as f:
        extraction = json.load(f)

    with open(args.db_data) as f:
        db_data = json.load(f)

    # Inject verbatims
    extraction["verbatims_sample"] = {
        "citoyens": db_data.get("verbatims_citoyens", []),
        "professionnels": db_data.get("verbatims_pros", []),
    }
    extraction["keywords_top"] = db_data.get("keywords", [])

    # Save back
    with open(args.extraction, "w", encoding="utf-8") as f:
        json.dump(extraction, f, ensure_ascii=False, indent=2)

    n_cit = len(extraction["verbatims_sample"]["citoyens"])
    n_pro = len(extraction["verbatims_sample"]["professionnels"])
    print(f"Injected {n_cit} citoyens + {n_pro} pros verbatims into {args.extraction}")


if __name__ == "__main__":
    main()
