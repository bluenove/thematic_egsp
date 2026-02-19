#!/usr/bin/env python3
"""
Extraction des verbatims "Accès aux soins" depuis PostgreSQL
et soumission du batch Claude pour analyse de tonalité.

Contextes :
  361 = "Où vous vous êtes senti pleinement soutenu pour vous faire soigner"
  362 = "Où vous avez rencontré des difficultés pour vous faire soigner"
"""

import json
import os
import sys
from pathlib import Path

import psycopg2
import anthropic

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent))
from batch_tonality import (
    create_batch_requests,
    submit_batch,
    wait_for_batch,
    process_results,
    aggregate_results,
    save_artefact,
)

# === CONFIG ===
DB_CONFIG = {
    "host": os.environ.get("PG_MT_HOST", "localhost"),
    "port": os.environ.get("PG_MT_PORT", "5432"),
    "dbname": os.environ.get("PG_MT_DB", "assembl"),
    "user": os.environ.get("PG_MT_USER", "postgres"),
    "password": os.environ.get("PG_MT_PASSWORD", ""),
}

CONTEXT_IDS = [361, 362]
OUTPUT_DIR = Path(__file__).parent.parent / "output" / "acces_soins"


def extract_verbatims():
    """Extrait les verbatims depuis PostgreSQL."""
    print("Connexion à PostgreSQL...")
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    query = """
        SELECT id, context_id, value_text
        FROM analyse_formatteddata
        WHERE context_id IN %s
        AND value_text IS NOT NULL
        AND LENGTH(TRIM(value_text)) >= 5
        ORDER BY context_id, id
    """
    cur.execute(query, (tuple(CONTEXT_IDS),))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    verbatims = [
        {"id": str(row[0]), "context_id": str(row[1]), "value_text": row[2]}
        for row in rows
    ]
    print(f"Verbatims extraits : {len(verbatims)}")
    print(f"  Context 361 (soutenu)    : {sum(1 for v in verbatims if v['context_id'] == '361')}")
    print(f"  Context 362 (difficultés): {sum(1 for v in verbatims if v['context_id'] == '362')}")
    return verbatims


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Batch tonalité - Accès aux soins")
    parser.add_argument("--batch-id", default=None, help="Reprendre un batch existant")
    parser.add_argument("--dry-run", action="store_true", help="Extraire sans soumettre")
    parser.add_argument("--model", default="claude-haiku-4-5-20251001")
    parser.add_argument("--poll-interval", type=int, default=30)
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    verbatims_path = OUTPUT_DIR / "verbatims_acces_soins.json"

    # --- Étape 1 : Extraction ---
    if verbatims_path.exists() and not args.batch_id:
        print(f"Fichier existant trouvé : {verbatims_path}")
        with open(verbatims_path, "r", encoding="utf-8") as f:
            verbatims = json.load(f)
        print(f"  {len(verbatims)} verbatims chargés depuis le cache")
    else:
        verbatims = extract_verbatims()
        with open(verbatims_path, "w", encoding="utf-8") as f:
            json.dump(verbatims, f, ensure_ascii=False)
        print(f"Verbatims sauvegardés : {verbatims_path}")

    if args.dry_run:
        # Montrer un échantillon de requêtes batch
        requests = create_batch_requests(verbatims[:5], model=args.model)
        sample_path = OUTPUT_DIR / "batch_requests_sample.json"
        with open(sample_path, "w", encoding="utf-8") as f:
            json.dump(requests, f, ensure_ascii=False, indent=2)
        print(f"\nDry run terminé. {len(verbatims)} verbatims prêts.")
        print(f"Échantillon de requêtes : {sample_path}")
        print(f"\nEstimation coût (Haiku batch 50% off) :")
        n = len(verbatims)
        input_tokens = n * 350
        output_tokens = n * 30
        cost = (input_tokens * 0.50 + output_tokens * 2.50) / 1_000_000
        print(f"  ~{input_tokens/1e6:.1f}M input tokens + ~{output_tokens/1e6:.1f}M output tokens")
        print(f"  Coût estimé : ~${cost:.2f}")
        return

    # --- Étape 2 : Batch API ---
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERREUR: ANTHROPIC_API_KEY non définie")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    if args.batch_id:
        print(f"Reprise du batch {args.batch_id}")
        batch = wait_for_batch(args.batch_id, client, args.poll_interval)
        results = process_results(args.batch_id, client)
    else:
        requests = create_batch_requests(verbatims, model=args.model)
        print(f"\nRequêtes batch créées : {len(requests)}")
        batch = submit_batch(requests, client)

        # Sauvegarder l'ID du batch pour reprise éventuelle
        batch_info = {"batch_id": batch.id, "n_requests": len(requests), "model": args.model}
        with open(OUTPUT_DIR / "batch_info.json", "w") as f:
            json.dump(batch_info, f, indent=2)
        print(f"Batch ID sauvegardé dans {OUTPUT_DIR / 'batch_info.json'}")

        batch = wait_for_batch(batch.id, client, args.poll_interval)
        results = process_results(batch.id, client)

    # --- Étape 3 : Agrégation ---
    aggregated = aggregate_results(results)
    output_path = OUTPUT_DIR / "04_tonality_acces_soins.json"
    save_artefact(str(output_path), aggregated)

    # Sauvegarder aussi les résultats détaillés complets
    detailed_path = OUTPUT_DIR / "04_tonality_detailed.json"
    with open(detailed_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Résultats détaillés : {detailed_path}")

    # --- Résumé ---
    print("\n" + "=" * 50)
    print("RÉSUMÉ - Tonalité Accès aux soins")
    print("=" * 50)
    print(f"Verbatims analysés : {aggregated['n_analyzed']}")
    print(f"Valides : {aggregated['n_valid']}")
    print(f"Erreurs : {aggregated['n_errors']}")
    print(f"Tonalité dominante : {aggregated['tonality']['dominant']}")
    print(f"\nDistribution :")
    for label, pct in aggregated["tonality"]["percentages"].items():
        bar = "█" * int(pct / 2)
        print(f"  {label:20s} {bar} {pct}%")

    if aggregated["tonality"].get("by_public"):
        print(f"\nPar public :")
        for pub, data in aggregated["tonality"]["by_public"].items():
            print(f"\n  {pub.upper()} (n={data['n']}) :")
            for label, pct in data["percentages"].items():
                print(f"    {label:20s} {pct}%")


if __name__ == "__main__":
    main()
