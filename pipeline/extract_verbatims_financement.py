#!/usr/bin/env python3
"""Extraction des verbatims pour la thématique Financement et épargne via MCP."""

import json
import os
import requests
from pathlib import Path

# Configuration
THEME = "financement"
CONTEXT_IDS_CITOYENS = [362, 365, 369, 396, 397]
CONTEXT_IDS_PROS = [404, 439, 440]
ALL_CONTEXT_IDS = CONTEXT_IDS_CITOYENS + CONTEXT_IDS_PROS

CONTEXT_LABELS = {
    362: "Q16 - Difficultés rencontrées (citoyens)",
    365: "Q19 - Attaché protection sociale (citoyens)",
    369: "Q23 - Priorités autres (citoyens)",
    396: "Q46 - Vos idées (citoyens)",
    397: "Q47 - Voeu générations futures (citoyens)",
    404: "Q53 - Difficultés métier (pros)",
    439: "Q84 - Vos idées (pros)",
    440: "Q85 - Voeu générations futures (pros)",
}

OUTPUT_DIR = Path(__file__).parent.parent / "output" / THEME
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MCP_URL = "http://localhost:53849"
CHUNK_SIZE = 10000


def execute_sql(sql: str):
    """Execute SQL via MCP pg-mt server."""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "execute_sql",
            "arguments": {"sql": sql}
        }
    }

    resp = requests.post(MCP_URL, json=payload, timeout=120)
    result = resp.json()

    if "error" in result:
        raise Exception(f"MCP Error: {result['error']}")

    content = result.get("result", {}).get("content", [])
    if content and len(content) > 0:
        text = content[0].get("text", "[]")
        return json.loads(text)
    return []


def extract_verbatims():
    """Extract all verbatims for the theme."""
    all_verbatims = []
    context_ids_str = ",".join(str(c) for c in ALL_CONTEXT_IDS)

    # Count total
    count_sql = f"""
        SELECT COUNT(*) as cnt
        FROM analyse_formatteddata fd
        WHERE fd.context_id IN ({context_ids_str})
          AND fd.value_text IS NOT NULL
          AND LENGTH(TRIM(fd.value_text)) >= 5
    """
    count_result = execute_sql(count_sql)
    total = count_result[0]["cnt"] if count_result else 0
    print(f"Total verbatims à extraire: {total}")

    # Extract by chunks
    offset = 0
    chunk_num = 0

    while offset < total:
        chunk_num += 1
        print(f"  Chunk {chunk_num}: offset {offset}...")

        sql = f"""
            SELECT fd.id, fd.value_text, fd.context_id
            FROM analyse_formatteddata fd
            WHERE fd.context_id IN ({context_ids_str})
              AND fd.value_text IS NOT NULL
              AND LENGTH(TRIM(fd.value_text)) >= 5
            ORDER BY fd.id
            LIMIT {CHUNK_SIZE} OFFSET {offset}
        """

        rows = execute_sql(sql)
        if not rows:
            break

        all_verbatims.extend(rows)
        print(f"    -> {len(rows)} verbatims extraits (total: {len(all_verbatims)})")
        offset += CHUNK_SIZE

    return all_verbatims


def main():
    print(f"\n{'='*60}")
    print(f"Extraction verbatims: {THEME.upper()}")
    print(f"Context IDs: {ALL_CONTEXT_IDS}")
    print(f"{'='*60}\n")

    verbatims = extract_verbatims()

    # Split by segment
    citoyens = [v for v in verbatims if v["context_id"] in CONTEXT_IDS_CITOYENS]
    pros = [v for v in verbatims if v["context_id"] in CONTEXT_IDS_PROS]

    print(f"\nRépartition:")
    print(f"  Citoyens: {len(citoyens)}")
    print(f"  Professionnels: {len(pros)}")

    # Stats by context
    print(f"\nPar contexte:")
    for ctx_id in ALL_CONTEXT_IDS:
        count = len([v for v in verbatims if v["context_id"] == ctx_id])
        label = CONTEXT_LABELS.get(ctx_id, f"Context {ctx_id}")
        print(f"  {ctx_id}: {count:,} - {label}")

    # Save
    output = {
        "theme": THEME,
        "total": len(verbatims),
        "citoyens": citoyens,
        "professionnels": pros,
        "context_labels": CONTEXT_LABELS,
    }

    output_path = OUTPUT_DIR / f"verbatims_{THEME}_complet.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Sauvegardé: {output_path}")
    print(f"   Taille: {output_path.stat().st_size / 1024 / 1024:.1f} MB")

    return output


if __name__ == "__main__":
    main()
