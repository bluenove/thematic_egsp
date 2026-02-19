#!/usr/bin/env python3
"""Extrait les données depuis MCP (pg-mt) et sauvegarde en JSON.

Ce script est conçu pour être exécuté par Claude Code avec les résultats MCP
injectés directement dans le code. Il produit db_extracted.json.
"""
import json
import sys
from pathlib import Path


def save_mcp_data(output_path, keywords, verbatims_citoyens, verbatims_pros, cross_segment):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    data = {
        "keywords": keywords,
        "verbatims_citoyens": verbatims_citoyens,
        "verbatims_pros": verbatims_pros,
        "cross_segment": cross_segment,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    size = Path(output_path).stat().st_size / 1024
    print(f"Saved: {len(keywords)} kw, {len(verbatims_citoyens)} cit, {len(verbatims_pros)} pro, {len(cross_segment)} xseg ({size:.1f} KB)")
    return output_path
