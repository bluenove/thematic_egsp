#!/usr/bin/env python3
"""Connecteur PostgreSQL pour extraire les données directement depuis pg-mt.

Utilise les mêmes credentials que le MCP pg-mt.
Usage autonome (hors MCP): nécessite psycopg2 et les variables d'env DB.
"""
import json
import os
import sys


def get_connection_params():
    """Récupère les paramètres de connexion depuis les variables d'environnement ou le config MCP."""
    # Essayer depuis les variables d'environnement
    params = {
        "host": os.environ.get("PGMT_HOST", "localhost"),
        "port": int(os.environ.get("PGMT_PORT", "5432")),
        "dbname": os.environ.get("PGMT_DATABASE", ""),
        "user": os.environ.get("PGMT_USER", ""),
        "password": os.environ.get("PGMT_PASSWORD", ""),
    }

    # Essayer de lire depuis le fichier MCP config
    if not params["dbname"]:
        mcp_config_paths = [
            os.path.expanduser("~/.claude/claude_desktop_config.json"),
            os.path.expanduser("~/.config/claude/claude_desktop_config.json"),
        ]
        for path in mcp_config_paths:
            if os.path.exists(path):
                try:
                    with open(path) as f:
                        config = json.load(f)
                    pg_mt = config.get("mcpServers", {}).get("pg-mt", {})
                    env = pg_mt.get("env", {})
                    if env:
                        params["host"] = env.get("PGHOST", params["host"])
                        params["port"] = int(env.get("PGPORT", params["port"]))
                        params["dbname"] = env.get("PGDATABASE", params["dbname"])
                        params["user"] = env.get("PGUSER", params["user"])
                        params["password"] = env.get("PGPASSWORD", params["password"])
                    # Also check args for connection string
                    args = pg_mt.get("args", [])
                    for arg in args:
                        if arg.startswith("postgresql://") or arg.startswith("postgres://"):
                            return {"dsn": arg}
                    break
                except Exception:
                    continue

    return params


def query(sql, params=None):
    """Exécute une requête SQL et retourne les résultats sous forme de liste de dicts."""
    try:
        import psycopg2
        import psycopg2.extras
    except ImportError:
        print("psycopg2 not installed. Install with: pip install psycopg2-binary")
        return []

    conn_params = get_connection_params()

    try:
        if "dsn" in conn_params:
            conn = psycopg2.connect(conn_params["dsn"])
        else:
            conn = psycopg2.connect(**conn_params)
        conn.set_session(readonly=True)
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"DB Error: {e}")
        return []


def extract_theme_data(theme_key, analysis_ids, citoyens_context_ids, pros_context_ids, output_path):
    """Extrait toutes les données nécessaires pour un thème et les sauvegarde en JSON."""
    aids = ",".join(str(a) for a in analysis_ids)
    cids = ",".join(str(c) for c in citoyens_context_ids)
    pids = ",".join(str(c) for c in pros_context_ids)

    print(f"Extracting data for theme {theme_key}...")

    # Keywords
    kw_sql = f"""
        SELECT sk.text AS keyword, COUNT(*) AS cnt
        FROM analyse_semantickeyword sk
        JOIN analyse_semanticgroup sg ON sk.semantic_group_id = sg.id
        WHERE sg.semantic_analysis_id IN ({aids})
        GROUP BY sk.text ORDER BY COUNT(*) DESC LIMIT 20
    """
    keywords = query(kw_sql)
    print(f"  Keywords: {len(keywords)}")

    # Verbatims citoyens
    vc_sql = f"""
        SELECT fd.id, fd.value_text, fd.context_id
        FROM analyse_formatteddata fd
        WHERE fd.context_id IN ({cids})
          AND fd.value_text IS NOT NULL AND LENGTH(fd.value_text) > 20
        ORDER BY RANDOM() LIMIT 200
    """
    verbatims_citoyens = query(vc_sql) if cids else []
    print(f"  Verbatims citoyens: {len(verbatims_citoyens)}")

    # Verbatims pros
    vp_sql = f"""
        SELECT fd.id, fd.value_text, fd.context_id
        FROM analyse_formatteddata fd
        WHERE fd.context_id IN ({pids})
          AND fd.value_text IS NOT NULL AND LENGTH(fd.value_text) > 20
        ORDER BY RANDOM() LIMIT 200
    """
    verbatims_pros = query(vp_sql) if pids else []
    print(f"  Verbatims pros: {len(verbatims_pros)}")

    # Cross-segment
    xs_sql = f"""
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
    """
    cross_segment = query(xs_sql)
    print(f"  Cross-segment: {len(cross_segment)}")

    # Save
    from pathlib import Path
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    data = {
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
    # Test connection
    rows = query("SELECT 1 AS test")
    if rows:
        print(f"Connection OK: {rows}")
    else:
        print("Connection failed. Check credentials.")
