#!/usr/bin/env python3
"""
Télécharge et traite les résultats de tonalité des batches.
"""

import os
import json
import requests
from collections import Counter

API_KEY = os.environ.get("ANTHROPIC_API_KEY")
BASE_DIR = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output"

# Batches à télécharger
BATCHES = {
    "environnement": "msgbatch_0171TikcAn7q9bDzquz6SJ9M",
    "innovation": "msgbatch_01BM36LDyBMindnXE7bFjyAM",
    "conditions_travail": "msgbatch_01WerMvsN9qRJrFgmVKio9LQ"
}

# Normalisation des labels de tonalité
TONALITY_MAP = {
    "constructif": "constructif",
    "revendicatif": "revendicatif",
    "factuel": "factuel",
    "constat": "factuel",
    "indignation": "indignation",
    "temoignage_vecu": "témoignage vécu",
    "témoignage vécu": "témoignage vécu",
    "temoignage": "témoignage vécu",
}


def download_batch_results(batch_id):
    """Télécharge les résultats d'un batch."""
    headers = {
        "anthropic-version": "2023-06-01",
        "x-api-key": API_KEY,
        "anthropic-beta": "message-batches-2024-09-24"
    }

    # Obtenir l'URL de téléchargement
    url = f"https://api.anthropic.com/v1/messages/batches/{batch_id}"
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    batch_info = resp.json()

    results_url = batch_info.get("results_url")
    if not results_url:
        print(f"  Pas d'URL de résultats pour {batch_id}")
        return None

    # Télécharger les résultats
    resp = requests.get(results_url, headers=headers)
    resp.raise_for_status()

    # Parser les résultats (format JSONL)
    results = []
    for line in resp.text.strip().split('\n'):
        if line:
            results.append(json.loads(line))

    return results


def normalize_tonality(tonality):
    """Normalise un label de tonalité."""
    tonality = tonality.lower().strip()
    return TONALITY_MAP.get(tonality, tonality)


def extract_json_from_text(text):
    """Extrait le JSON d'un texte qui peut contenir des backticks markdown."""
    import re
    # Essayer d'extraire le JSON des backticks
    match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
    if match:
        return match.group(1)
    # Sinon, essayer de parser directement
    return text


def process_results(results):
    """Traite les résultats et compte les tonalités."""
    tonality_counts = Counter()

    for item in results:
        if item.get("result", {}).get("type") == "succeeded":
            content = item["result"]["message"]["content"]
            if content and len(content) > 0:
                text = content[0].get("text", "")
                try:
                    json_text = extract_json_from_text(text)
                    parsed = json.loads(json_text)
                    tonality = normalize_tonality(parsed.get("tonalite", "indéterminé"))
                    tonality_counts[tonality] += 1
                except:
                    tonality_counts["indéterminé"] += 1

    return tonality_counts


def main():
    if not API_KEY:
        print("ERREUR: ANTHROPIC_API_KEY non définie")
        return

    for theme, batch_id in BATCHES.items():
        print(f"\n{'='*60}")
        print(f"THÉMATIQUE: {theme.upper()}")
        print(f"Batch: {batch_id}")
        print(f"{'='*60}")

        # Vérifier si déjà téléchargé
        output_dir = f"{BASE_DIR}/{theme}"
        stats_file = f"{output_dir}/tonality_stats.json"

        if os.path.exists(stats_file):
            print(f"  Déjà traité: {stats_file}")
            with open(stats_file, 'r') as f:
                stats = json.load(f)
            print(f"  Total: {stats.get('total', 0)}")
            continue

        # Télécharger
        print(f"  Téléchargement...")
        try:
            results = download_batch_results(batch_id)
            if not results:
                continue
            print(f"  {len(results)} résultats téléchargés")
        except Exception as e:
            print(f"  ERREUR: {e}")
            continue

        # Traiter
        print(f"  Traitement...")
        tonality_counts = process_results(results)
        total = sum(tonality_counts.values())

        # Stats
        stats = {
            "total": total,
            "by_tonality": dict(tonality_counts),
            "by_tonality_pct": {k: round(100*v/total, 1) for k, v in tonality_counts.items()}
        }

        # Sauvegarder
        os.makedirs(output_dir, exist_ok=True)
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)

        print(f"  Sauvegardé: {stats_file}")
        print(f"  Total: {total}")
        for tonality, count in sorted(tonality_counts.items(), key=lambda x: -x[1]):
            pct = 100 * count / total
            print(f"    {tonality}: {count} ({pct:.1f}%)")


if __name__ == "__main__":
    main()
