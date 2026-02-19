#!/usr/bin/env python3
"""
Récupère les résultats batch Anthropic pour la gouvernance
et calcule la tonalité détaillée par segment et par contexte.

Le custom_id du batch est: gouvernance_{verbatim_id}_{index}
On fait la jointure avec le fichier verbatims pour obtenir context_id et segment.
"""

import json
import os
import re
import sys
from pathlib import Path
from collections import Counter

OUTPUT_DIR = Path(__file__).parent / "output" / "gouvernance"
VERBATIMS_PATH = OUTPUT_DIR / "verbatims_gouvernance_complet.json"
BATCH_INFO_PATH = OUTPUT_DIR / "batch_gouvernance_info.json"
OUTPUT_PATH = OUTPUT_DIR / "04_tonality_gouvernance_normalized.json"

TONALITY_LABELS = [
    "revendicatif", "constructif", "pragmatique",
    "témoignage vécu", "inquiétude", "satisfaction",
    "indignation", "factuel"
]

NORMALIZE_MAP = {
    "temoignage_vecu": "témoignage vécu",
    "temoignage vecu": "témoignage vécu",
    "témoignage_vécu": "témoignage vécu",
    "teemoignage_vecu": "témoignage vécu",
    "temoignage_vécu": "témoignage vécu",
    "témoignage_vecu": "témoignage vécu",
    "temoignage": "témoignage vécu",
    "constat": "factuel",
    "neutre": "factuel",
    "colère": "indignation",
    "colere": "indignation",
    "crainte": "inquiétude",
    "peur": "inquiétude",
    "proposition": "constructif",
    "revendication": "revendicatif",
}

CONTEXT_LABELS = {
    "369": {"name": "Priorités autres (citoyens)", "public": "citoyens"},
    "396": {"name": "Vos idées (citoyens)", "public": "citoyens"},
    "397": {"name": "Vœu générations futures (citoyens)", "public": "citoyens"},
    "404": {"name": "Difficultés métier (pros)", "public": "professionnels"},
    "406": {"name": "Priorités autres (pros)", "public": "professionnels"},
    "439": {"name": "Vos idées (pros)", "public": "professionnels"},
    "440": {"name": "Vœu générations futures (pros)", "public": "professionnels"},
}


def normalize_label(label):
    if not label:
        return None
    label = label.strip().lower()
    if label in TONALITY_LABELS:
        return label
    if label in NORMALIZE_MAP:
        return NORMALIZE_MAP[label]
    for valid in TONALITY_LABELS:
        if valid.replace(" ", "") == label.replace(" ", "").replace("_", ""):
            return valid
    return None


def process_batch_results(batch_id, client, verbatim_map):
    """Récupère et normalise les résultats d'un batch."""
    results = []
    errors = 0
    parse_errors = 0
    unmapped = 0

    print(f"  Téléchargement du batch {batch_id}...")
    for result in client.messages.batches.results(batch_id):
        custom_id = result.custom_id
        # Format: gouvernance_{verbatim_id}_{index}
        parts = custom_id.split("_")
        verbatim_id = parts[1] if len(parts) > 1 else custom_id

        # Lookup context_id and segment from verbatim map
        vinfo = verbatim_map.get(int(verbatim_id))
        if not vinfo:
            unmapped += 1
            context_id = "unknown"
            segment = "unknown"
        else:
            context_id = str(vinfo["context_id"])
            segment = vinfo["segment"]

        if result.result.type != "succeeded":
            errors += 1
            continue

        text_content = result.result.message.content[0].text if result.result.message.content else ""
        clean = text_content.strip()

        if clean.startswith("```"):
            clean = clean.split("\n", 1)[1] if "\n" in clean else clean[3:]
            if clean.endswith("```"):
                clean = clean[:-3]
            clean = clean.strip()
        if clean.startswith("json"):
            clean = clean[4:].strip()

        parsed = None
        try:
            parsed = json.loads(clean)
        except json.JSONDecodeError:
            json_match = re.search(r'\{[^}]+\}', clean)
            if json_match:
                try:
                    parsed = json.loads(json_match.group())
                except json.JSONDecodeError:
                    pass
            if not parsed:
                tonalite_match = re.search(r'"tonalite"\s*:\s*"([^"]+)"', clean)
                score_match = re.search(r'"score"\s*:\s*([\d.]+)', clean)
                if tonalite_match:
                    parsed = {
                        "tonalite": tonalite_match.group(1),
                        "score": float(score_match.group(1)) if score_match else 0.5,
                        "secondaire": "unknown"
                    }

        if parsed:
            tonalite = normalize_label(parsed.get("tonalite"))
            if tonalite:
                results.append({
                    "id": verbatim_id,
                    "context_id": context_id,
                    "segment": segment,
                    "tonalite": tonalite,
                    "score": parsed.get("score", 0.5),
                    "secondaire": normalize_label(parsed.get("secondaire")) or "unknown"
                })
            else:
                parse_errors += 1
        else:
            parse_errors += 1

    print(f"  -> {len(results)} OK, {errors} erreurs API, {parse_errors} erreurs parse, {unmapped} non-mappés")
    return results


def aggregate(results):
    """Agrège les résultats par public et par contexte."""
    valid = [r for r in results if r["tonalite"] in TONALITY_LABELS]
    total_valid = len(valid)

    # Distribution globale
    counts = Counter(r["tonalite"] for r in valid)
    pcts = {k: round(v / total_valid * 100, 1) for k, v in counts.most_common()} if total_valid else {}

    # Par contexte
    by_context = {}
    for ctx_id in sorted(set(r["context_id"] for r in valid)):
        ctx_results = [r for r in valid if r["context_id"] == ctx_id]
        if len(ctx_results) >= 10:
            ctx_counts = Counter(r["tonalite"] for r in ctx_results)
            ctx_total = sum(ctx_counts.values())
            ctx_info = CONTEXT_LABELS.get(ctx_id, {"name": f"Context {ctx_id}", "public": "unknown"})
            by_context[ctx_id] = {
                "name": ctx_info["name"],
                "public": ctx_info["public"],
                "n": len(ctx_results),
                "distribution": dict(ctx_counts),
                "percentages": {k: round(v / ctx_total * 100, 1) for k, v in ctx_counts.most_common()},
            }

    # Par public (using segment field directly)
    by_public = {}
    for pub in ["citoyens", "professionnels"]:
        pub_results = [r for r in valid if r["segment"] == pub]
        if pub_results:
            pub_counts = Counter(r["tonalite"] for r in pub_results)
            pub_total = sum(pub_counts.values())
            by_public[pub] = {
                "n": len(pub_results),
                "distribution": dict(pub_counts),
                "percentages": {k: round(v / pub_total * 100, 1) for k, v in pub_counts.most_common()},
            }

    # Confiance moyenne
    avg_confidence = {}
    for label in TONALITY_LABELS:
        scores = [r["score"] for r in valid if r["tonalite"] == label]
        if scores:
            avg_confidence[label] = round(sum(scores) / len(scores), 3)

    # Distribution secondaire
    secondary_counts = Counter(r["secondaire"] for r in valid if r["secondaire"] != "unknown")
    sec_total = sum(secondary_counts.values()) or 1
    secondary_pcts = {k: round(v / sec_total * 100, 1) for k, v in secondary_counts.most_common()}

    return {
        "n_analyzed": len(results),
        "n_valid": total_valid,
        "n_errors": len(results) - total_valid,
        "model": "claude-haiku-4-5-20251001",
        "method": "claude_batch_api",
        "normalized": True,
        "tonality": {
            "distribution": dict(counts),
            "percentages": pcts,
            "dominant": counts.most_common(1)[0][0] if counts else None,
            "by_public": by_public,
            "by_context": by_context,
            "avg_confidence": avg_confidence,
            "secondary_distribution": secondary_pcts,
        }
    }


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERREUR: ANTHROPIC_API_KEY non définie")
        sys.exit(1)

    import anthropic
    client = anthropic.Anthropic(api_key=api_key)

    # Charger les verbatims pour mapping id -> context_id/segment
    print(f"Chargement des verbatims: {VERBATIMS_PATH}")
    with open(VERBATIMS_PATH, "r", encoding="utf-8") as f:
        verbatims = json.load(f)

    # Créer le mapping id -> {context_id, segment}
    verbatim_map = {}
    for v in verbatims:
        verbatim_map[v["id"]] = {"context_id": v["context_id"], "segment": v["segment"]}
    print(f"  {len(verbatim_map)} verbatims chargés pour mapping")

    # Charger batch info
    with open(BATCH_INFO_PATH, "r") as f:
        batch_info = json.load(f)

    print(f"\nRécupération de {len(batch_info['batch_ids'])} batch(es) pour gouvernance...")

    # Récupérer les résultats de tous les batches
    all_results = []
    for bi in batch_info["batch_ids"]:
        results = process_batch_results(bi["batch_id"], client, verbatim_map)
        all_results.extend(results)
        print(f"  Batch {bi['index']}: {len(results)} résultats")

    print(f"\nTotal: {len(all_results)} résultats récupérés")

    # Agréger
    aggregated = aggregate(all_results)

    # Sauvegarder
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(aggregated, f, ensure_ascii=False, indent=2)
    print(f"\nFichier sauvegardé: {OUTPUT_PATH}")

    # Résumé
    print(f"\n=== Résumé ===")
    print(f"Total analysés: {aggregated['n_analyzed']}")
    print(f"Total valides: {aggregated['n_valid']}")
    print(f"\nTonalité globale:")
    for k, v in aggregated['tonality']['percentages'].items():
        print(f"  {k}: {v}%")
    print(f"\nPar public:")
    for pub, data in aggregated['tonality']['by_public'].items():
        print(f"  {pub} (n={data['n']}):")
        for k, v in data['percentages'].items():
            print(f"    {k}: {v}%")
    print(f"\nPar contexte:")
    for ctx_id, data in aggregated['tonality']['by_context'].items():
        print(f"  {ctx_id} - {data['name']} (n={data['n']}):")
        top3 = list(data['percentages'].items())[:3]
        for k, v in top3:
            print(f"    {k}: {v}%")


if __name__ == "__main__":
    main()
