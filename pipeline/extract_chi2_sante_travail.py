#!/usr/bin/env python3
"""Extrait les données Chi² pour Santé au travail via MCP et les sauvegarde."""
import json
import requests
import base64
from pathlib import Path

MCP_URL = "https://consultation.placedelasante.fr/mcp"
MCP_AUTH = base64.b64encode(b"placedelasante:Mzn06mvl+HKNvw").decode()
OUTPUT_DIR = Path(__file__).parent.parent / "output" / "sante_travail_full"


def mcp_execute_sql(sql):
    payload = {
        "jsonrpc": "2.0", "id": 1,
        "method": "tools/call",
        "params": {"name": "execute_sql", "arguments": {"sql": sql}}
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
            raise Exception(f"No result in SSE: {resp.text[:500]}")
    else:
        result = resp.json()
    content = result.get("result", {}).get("content", [])
    for item in content:
        if item.get("type") == "text":
            return json.loads(item["text"])
    return result


# Analysis IDs pour Santé au travail: 373, 374, 384, 417
sql = """
SELECT
    CASE
        WHEN fd.context_id BETWEEN 344 AND 397 THEN 'citoyens'
        WHEN fd.context_id BETWEEN 398 AND 440 THEN 'professionnels'
        ELSE 'autre'
    END AS segment,
    sg.name AS groupe,
    sg.id AS group_id,
    COUNT(vfd.id) AS cnt
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id IN (373, 374, 384, 417)
GROUP BY segment, sg.name, sg.id
ORDER BY cnt DESC
"""

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
print("Extraction données Chi² Santé au travail...")
result = mcp_execute_sql(sql)
rows = result.get("data", {}).get("rows", [])
print(f"  {len(rows)} lignes extraites")

out_path = OUTPUT_DIR / "chi2_raw_data.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print(f"  Sauvegardé: {out_path}")
