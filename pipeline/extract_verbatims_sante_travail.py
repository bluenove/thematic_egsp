#!/usr/bin/env python3
"""
Extrait les verbatims "Santé au travail" via l'endpoint MCP PostgreSQL
et les sauvegarde en JSON pour le pipeline NLP.
"""

import json
import requests
import base64
from pathlib import Path

# Config MCP
MCP_URL = "https://consultation.placedelasante.fr/mcp"
MCP_AUTH = base64.b64encode(b"placedelasante:Mzn06mvl+HKNvw").decode()

# Santé au travail: 2 questions citoyens + 2 questions professionnels
CONTEXT_IDS_CITOYENS = [393, 394]
CONTEXT_IDS_PROS = [404, 437]
ALL_CONTEXT_IDS = CONTEXT_IDS_CITOYENS + CONTEXT_IDS_PROS

CONTEXT_LABELS = {
    393: "Citoyens - Habitudes pour protéger sa santé",
    394: "Citoyens - Santé mentale",
    404: "Pros - Difficultés exercice métier",
    437: "Pros - Actions prévention",
}

CHUNK_SIZE = 10000
OUTPUT_DIR = Path(__file__).parent.parent / "output" / "sante_travail"


def mcp_execute_sql(sql):
    """Exécute une requête SQL via le MCP endpoint."""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "execute_sql",
            "arguments": {"sql": sql}
        }
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "Authorization": f"Basic {MCP_AUTH}",
    }
    resp = requests.post(MCP_URL, json=payload, headers=headers, timeout=120)
    resp.raise_for_status()

    ct = resp.headers.get("Content-Type", "")
    if "text/event-stream" in ct:
        result = None
        for line in resp.text.split("\n"):
            if line.startswith("data: "):
                data = json.loads(line[6:])
                if data.get("jsonrpc") == "2.0" and "result" in data:
                    result = data
        if not result:
            raise Exception(f"No result in SSE response: {resp.text[:500]}")
    else:
        result = resp.json()
    if "error" in result:
        raise Exception(f"MCP error: {result['error']}")
    content = result.get("result", {}).get("content", [])
    for item in content:
        if item.get("type") == "text":
            return json.loads(item["text"])
    return result


def extract_all():
    """Extrait tous les verbatims par chunks."""
    all_verbatims = []

    for ctx_id in ALL_CONTEXT_IDS:
        offset = 0
        ctx_total = 0
        label = CONTEXT_LABELS.get(ctx_id, f"Context {ctx_id}")
        print(f"\n  [{ctx_id}] {label}")
        while True:
            sql = f"""
                SELECT id, context_id, value_text
                FROM analyse_formatteddata
                WHERE context_id = {ctx_id}
                AND value_text IS NOT NULL
                AND LENGTH(TRIM(value_text)) >= 5
                ORDER BY id
                LIMIT {CHUNK_SIZE} OFFSET {offset}
            """
            print(f"    Extracting offset {offset}...")
            result = mcp_execute_sql(sql)

            rows = result.get("data", {}).get("rows", [])
            if not rows:
                break

            for row in rows:
                all_verbatims.append({
                    "id": str(row["id"]),
                    "context_id": str(row["context_id"]),
                    "value_text": row["value_text"]
                })

            ctx_total += len(rows)
            offset += CHUNK_SIZE
            print(f"      -> {len(rows)} rows (total: {ctx_total})")

            if len(rows) < CHUNK_SIZE:
                break

        print(f"    Total {label}: {ctx_total} verbatims")

    return all_verbatims


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "verbatims_sante_travail_complet.json"

    print(f"=" * 60)
    print(f"Extraction des verbatims SANTÉ AU TRAVAIL")
    print(f"Contexts citoyens: {CONTEXT_IDS_CITOYENS}")
    print(f"Contexts pros: {CONTEXT_IDS_PROS}")
    print(f"Endpoint: {MCP_URL}")
    print(f"=" * 60)

    verbatims = extract_all()

    # Séparer par public
    citoyens = [v for v in verbatims if int(v["context_id"]) in CONTEXT_IDS_CITOYENS]
    pros = [v for v in verbatims if int(v["context_id"]) in CONTEXT_IDS_PROS]

    # Sauvegarder au format attendu par le pipeline (dict avec citoyens/pros)
    output_data = {
        "citoyens": citoyens,
        "professionnels": pros
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False)

    print(f"\n{'=' * 60}")
    print(f"Total: {len(verbatims)} verbatims extraits")
    print(f"  Citoyens:")
    for ctx_id in CONTEXT_IDS_CITOYENS:
        n = sum(1 for v in verbatims if v["context_id"] == str(ctx_id))
        print(f"    Context {ctx_id} ({CONTEXT_LABELS[ctx_id]}): {n}")
    print(f"    Sous-total citoyens: {len(citoyens)}")
    print(f"  Professionnels:")
    for ctx_id in CONTEXT_IDS_PROS:
        n = sum(1 for v in verbatims if v["context_id"] == str(ctx_id))
        print(f"    Context {ctx_id} ({CONTEXT_LABELS[ctx_id]}): {n}")
    print(f"    Sous-total professionnels: {len(pros)}")
    print(f"\nFichier: {output_path}")
    print(f"Taille: {output_path.stat().st_size / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    main()
