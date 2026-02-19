#!/usr/bin/env python3
"""Combine MCP results files into a single verbatims JSON file."""
import json
import os
from pathlib import Path

MCP_RESULTS_DIR = Path("/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results")
OUTPUT_PATH = Path("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/sante_travail/verbatims_sante_travail_complet.json")

# Context IDs pour Santé au travail
CONTEXT_IDS_CITOYENS = [393, 394]
CONTEXT_IDS_PROS = [404, 437]

def main():
    all_verbatims = []
    files = sorted(MCP_RESULTS_DIR.glob("mcp-pg-mt-execute_sql-*.txt"))

    print(f"Combinaison de {len(files)} fichiers MCP...")

    for fpath in files:
        print(f"  Traitement: {fpath.name}")
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                wrapper = json.load(f)

            # Le format est [{"type": "text", "text": "{JSON}"}]
            for item in wrapper:
                if item.get("type") == "text":
                    inner = json.loads(item["text"])
                    rows = inner.get("data", {}).get("rows", [])
                    for row in rows:
                        all_verbatims.append({
                            "id": str(row["id"]),
                            "context_id": str(row["context_id"]),
                            "value_text": row["value_text"]
                        })
                    print(f"    -> {len(rows)} verbatims")
        except Exception as e:
            print(f"    ERREUR: {e}")

    # Dédupliquer par ID
    seen = set()
    unique = []
    for v in all_verbatims:
        if v["id"] not in seen:
            seen.add(v["id"])
            unique.append(v)

    print(f"\n  Total brut: {len(all_verbatims)}")
    print(f"  Total unique: {len(unique)}")

    # Séparer par public
    citoyens = [v for v in unique if int(v["context_id"]) in CONTEXT_IDS_CITOYENS]
    pros = [v for v in unique if int(v["context_id"]) in CONTEXT_IDS_PROS]

    output_data = {
        "citoyens": citoyens,
        "professionnels": pros
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False)

    print(f"\n  Citoyens: {len(citoyens)}")
    for ctx_id in CONTEXT_IDS_CITOYENS:
        n = sum(1 for v in citoyens if v["context_id"] == str(ctx_id))
        print(f"    Context {ctx_id}: {n}")
    print(f"  Professionnels: {len(pros)}")
    for ctx_id in CONTEXT_IDS_PROS:
        n = sum(1 for v in pros if v["context_id"] == str(ctx_id))
        print(f"    Context {ctx_id}: {n}")

    print(f"\n  Fichier: {OUTPUT_PATH}")
    print(f"  Taille: {OUTPUT_PATH.stat().st_size / 1024 / 1024:.1f} MB")

if __name__ == "__main__":
    main()
