#!/usr/bin/env python3
"""Client HTTP MCP pour extraire les données depuis pg-mt.

Utilise l'endpoint MCP HTTP de la consultation.
"""
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path


DEFAULT_MCP_URL = "https://consultation.placedelasante.fr/mcp"
DEFAULT_AUTH = "Basic cGxhY2VkZWxhc2FudGU6TXpuMDZtdmwrSEtOdnc="


class MCPClient:
    def __init__(self, url=None, auth=None):
        self.url = url or DEFAULT_MCP_URL
        self.auth = auth or DEFAULT_AUTH
        self._initialized = False
        self._session_id = None

    def _send(self, method, params=None):
        """Envoie une requête JSON-RPC au serveur MCP."""
        import uuid
        payload = {
            "jsonrpc": "2.0",
            "method": method,
            "id": str(uuid.uuid4()),
        }
        if params:
            payload["params"] = params

        data = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Authorization": self.auth,
        }
        if self._session_id:
            headers["Mcp-Session-Id"] = self._session_id

        req = urllib.request.Request(self.url, data=data, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                # Check for session ID in response headers
                session_id = resp.headers.get("Mcp-Session-Id")
                if session_id:
                    self._session_id = session_id
                body = json.loads(resp.read().decode("utf-8"))
                return body
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8")
            print(f"HTTP Error {e.code}: {body[:500]}")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None

    def initialize(self):
        """Initialise la session MCP."""
        if self._initialized:
            return True
        resp = self._send("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "pipeline-nlp", "version": "1.0.0"}
        })
        if resp and "result" in resp:
            self._initialized = True
            # Send initialized notification
            self._send("notifications/initialized")
            return True
        return False

    def execute_sql(self, sql):
        """Exécute une requête SQL via MCP et retourne les lignes."""
        if not self._initialized:
            self.initialize()

        resp = self._send("tools/call", {
            "name": "execute_sql",
            "arguments": {"sql": sql}
        })

        if not resp or "result" not in resp:
            return []

        result = resp["result"]
        # Parse MCP tool result format
        content = result.get("content", [])
        for item in content:
            if item.get("type") == "text":
                try:
                    data = json.loads(item["text"])
                    if isinstance(data, dict) and "rows" in data.get("data", {}):
                        return data["data"]["rows"]
                    elif isinstance(data, dict) and "rows" in data:
                        return data["rows"]
                    elif isinstance(data, list):
                        return data
                except json.JSONDecodeError:
                    pass
        return []


def extract_theme_data(theme_key, analysis_ids, citoyens_context_ids, pros_context_ids, output_path):
    """Extrait toutes les données pour un thème via MCP HTTP."""
    client = MCPClient()

    aids = ",".join(str(a) for a in analysis_ids)
    cids = ",".join(str(c) for c in citoyens_context_ids)
    pids = ",".join(str(c) for c in pros_context_ids)

    print(f"Connecting to MCP: {client.url}")
    if not client.initialize():
        print("ERROR: Cannot connect to MCP server")
        return None

    print(f"Extracting data for theme {theme_key}...")

    # Keywords
    keywords = client.execute_sql(f"""
        SELECT sk.text AS keyword, COUNT(*) AS cnt
        FROM analyse_semantickeyword sk
        JOIN analyse_semanticgroup sg ON sk.semantic_group_id = sg.id
        WHERE sg.semantic_analysis_id IN ({aids})
        GROUP BY sk.text ORDER BY COUNT(*) DESC LIMIT 20
    """)
    print(f"  Keywords: {len(keywords)}")

    # Verbatims citoyens
    verbatims_citoyens = client.execute_sql(f"""
        SELECT fd.id, fd.value_text, fd.context_id
        FROM analyse_formatteddata fd
        WHERE fd.context_id IN ({cids})
          AND fd.value_text IS NOT NULL AND LENGTH(fd.value_text) > 20
        ORDER BY RANDOM() LIMIT 200
    """) if cids else []
    print(f"  Verbatims citoyens: {len(verbatims_citoyens)}")

    # Verbatims pros
    verbatims_pros = client.execute_sql(f"""
        SELECT fd.id, fd.value_text, fd.context_id
        FROM analyse_formatteddata fd
        WHERE fd.context_id IN ({pids})
          AND fd.value_text IS NOT NULL AND LENGTH(fd.value_text) > 20
        ORDER BY RANDOM() LIMIT 200
    """) if pids else []
    print(f"  Verbatims pros: {len(verbatims_pros)}")

    # Cross-segment
    cross_segment = client.execute_sql(f"""
        SELECT
            CASE
                WHEN fd.context_id BETWEEN 344 AND 397 THEN 'citoyens'
                WHEN fd.context_id BETWEEN 398 AND 440 THEN 'professionnels'
                ELSE 'autre'
            END AS segment,
            sg.name AS groupe, sg.id AS group_id, COUNT(vfd.id) AS cnt
        FROM analyse_semanticgroup_validated_formatted_data vfd
        JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
        JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
        WHERE sg.semantic_analysis_id IN ({aids})
        GROUP BY segment, sg.name, sg.id ORDER BY cnt DESC
    """)
    print(f"  Cross-segment: {len(cross_segment)}")

    # Save
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    data = {
        "theme_key": theme_key,
        "keywords": keywords,
        "verbatims_citoyens": verbatims_citoyens,
        "verbatims_pros": verbatims_pros,
        "cross_segment": cross_segment,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(f"  Saved to {output_path} ({Path(output_path).stat().st_size / 1024:.1f} KB)")
    return data


if __name__ == "__main__":
    # Test: extract for Accès aux soins
    extract_theme_data(
        "3_acces_soins",
        analysis_ids=[341, 342, 420, 437, 439],
        citoyens_context_ids=[361, 362, 396, 397],
        pros_context_ids=[439, 440],
        output_path="output/3_acces_soins/db_extracted.json"
    )
