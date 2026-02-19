#!/usr/bin/env python3
"""
Extrait les verbatims "Accès aux soins" via l'endpoint MCP PostgreSQL
et les sauvegarde en JSON pour le batch Claude.
"""

import json
import requests
import base64
from pathlib import Path

# Config MCP
MCP_URL = "https://consultation.placedelasante.fr/mcp"
MCP_AUTH = base64.b64encode(b"placedelasante:Mzn06mvl+HKNvw").decode()

CONTEXT_IDS = [361, 362]
CHUNK_SIZE = 10000
OUTPUT_DIR = Path(__file__).parent.parent / "output" / "acces_soins"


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

    # Handle SSE or JSON response
    ct = resp.headers.get("Content-Type", "")
    if "text/event-stream" in ct:
        # Parse SSE events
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
    # Parse the tool result
    content = result.get("result", {}).get("content", [])
    for item in content:
        if item.get("type") == "text":
            return json.loads(item["text"])
    return result


def extract_all():
    """Extrait tous les verbatims par chunks."""
    all_verbatims = []

    for ctx_id in CONTEXT_IDS:
        offset = 0
        ctx_total = 0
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
            print(f"  Extracting context {ctx_id}, offset {offset}...")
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
            print(f"    -> {len(rows)} rows (total context {ctx_id}: {ctx_total})")

            if len(rows) < CHUNK_SIZE:
                break

        print(f"  Context {ctx_id}: {ctx_total} verbatims")

    return all_verbatims


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "verbatims_acces_soins.json"

    print(f"Extraction des verbatims Accès aux soins (contexts {CONTEXT_IDS})")
    print(f"Endpoint: {MCP_URL}")
    print()

    verbatims = extract_all()

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(verbatims, f, ensure_ascii=False)

    print(f"\n{'='*50}")
    print(f"Total: {len(verbatims)} verbatims extraits")
    print(f"  Context 361 (soutenu)    : {sum(1 for v in verbatims if v['context_id'] == '361')}")
    print(f"  Context 362 (difficultés): {sum(1 for v in verbatims if v['context_id'] == '362')}")
    print(f"Fichier: {output_path}")
    print(f"Taille: {output_path.stat().st_size / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    main()
