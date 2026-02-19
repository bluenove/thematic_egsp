#!/usr/bin/env python3
"""
Normalise les résultats de tonalité du batch Claude.
- Corrige les variantes de labels (temoignage_vecu → témoignage vécu, etc.)
- Récupère les erreurs de parsing avec un parsing plus tolérant
- Recalcule les agrégats et split par contexte (361=soutenu / 362=difficultés)
"""

import json
import re
import os
import sys
from collections import Counter
from pathlib import Path

import anthropic

BATCH_ID = "msgbatch_01Jewmg5Nqdj4ruhwqJMYt7D"

TONALITY_LABELS = [
    "revendicatif", "constructif", "pragmatique",
    "témoignage vécu", "inquiétude", "satisfaction",
    "indignation", "factuel"
]

# Mapping de normalisation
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

OUTPUT_DIR = Path(__file__).parent.parent / "output" / "acces_soins"


def normalize_label(label):
    """Normalise un label de tonalité."""
    if not label:
        return None
    label = label.strip().lower()
    if label in TONALITY_LABELS:
        return label
    if label in NORMALIZE_MAP:
        return NORMALIZE_MAP[label]
    # Fuzzy match
    for valid in TONALITY_LABELS:
        if valid.replace(" ", "") == label.replace(" ", "").replace("_", ""):
            return valid
        if label in valid or valid in label:
            return valid
    return None


def try_parse_response(text):
    """Tente de parser la réponse du modèle avec tolérance."""
    if not text:
        return None

    clean = text.strip()

    # Enlever markdown code blocks
    if clean.startswith("```"):
        clean = clean.split("\n", 1)[1] if "\n" in clean else clean[3:]
        if clean.endswith("```"):
            clean = clean[:-3]
        clean = clean.strip()
    if clean.startswith("json"):
        clean = clean[4:].strip()

    # Tenter le parsing JSON direct
    try:
        parsed = json.loads(clean)
        return parsed
    except json.JSONDecodeError:
        pass

    # Tenter d'extraire un objet JSON du texte
    json_match = re.search(r'\{[^}]+\}', clean)
    if json_match:
        try:
            parsed = json.loads(json_match.group())
            return parsed
        except json.JSONDecodeError:
            pass

    # Extraction par regex
    tonalite_match = re.search(r'"tonalite"\s*:\s*"([^"]+)"', clean)
    score_match = re.search(r'"score"\s*:\s*([\d.]+)', clean)
    secondaire_match = re.search(r'"secondaire"\s*:\s*"([^"]+)"', clean)

    if tonalite_match:
        return {
            "tonalite": tonalite_match.group(1),
            "score": float(score_match.group(1)) if score_match else 0.5,
            "secondaire": secondaire_match.group(1) if secondaire_match else "unknown"
        }

    return None


def process_all_results(client):
    """Re-télécharge et traite tous les résultats du batch."""
    results = []
    errors = 0
    recovered = 0

    print(f"Téléchargement des résultats du batch {BATCH_ID}...")

    for result in client.messages.batches.results(BATCH_ID):
        custom_id = result.custom_id
        parts = custom_id.split("_")
        verbatim_id = parts[1] if len(parts) > 1 else custom_id
        context_id = parts[2] if len(parts) > 2 else "unknown"

        if result.result.type == "succeeded":
            message = result.result.message
            text_content = message.content[0].text if message.content else ""

            parsed = try_parse_response(text_content)

            if parsed:
                tonalite_raw = parsed.get("tonalite", "unknown")
                tonalite = normalize_label(tonalite_raw)
                secondaire_raw = parsed.get("secondaire", "unknown")
                secondaire = normalize_label(secondaire_raw) or secondaire_raw

                if tonalite:
                    results.append({
                        "id": verbatim_id,
                        "context_id": context_id,
                        "tonalite": tonalite,
                        "score": parsed.get("score", 0.5),
                        "secondaire": secondaire
                    })
                    if tonalite_raw != tonalite:
                        recovered += 1
                else:
                    errors += 1
                    results.append({
                        "id": verbatim_id,
                        "context_id": context_id,
                        "tonalite": "parse_error",
                        "score": 0.0,
                        "secondaire": "unknown",
                        "raw_label": tonalite_raw
                    })
            else:
                errors += 1
                results.append({
                    "id": verbatim_id,
                    "context_id": context_id,
                    "tonalite": "parse_error",
                    "score": 0.0,
                    "secondaire": "unknown",
                    "raw": text_content[:200]
                })
        else:
            errors += 1

    print(f"Résultats: {len(results)} total, {errors} erreurs résiduelles, {recovered} normalisés")
    return results, errors, recovered


def aggregate(results):
    """Agrège les résultats normalisés."""
    valid = [r for r in results if r["tonalite"] not in ("unknown", "parse_error")]
    total = len(results)

    # Distribution globale
    counts = Counter(r["tonalite"] for r in valid)
    pcts = {k: round(v / len(valid) * 100, 1) for k, v in counts.most_common()}

    # Par contexte
    by_context = {}
    context_labels = {
        "361": "soutenu",
        "362": "difficultés"
    }
    for ctx_id, ctx_label in context_labels.items():
        ctx_results = [r for r in valid if r["context_id"] == ctx_id]
        if ctx_results:
            ctx_counts = Counter(r["tonalite"] for r in ctx_results)
            ctx_pcts = {k: round(v / len(ctx_results) * 100, 1) for k, v in ctx_counts.most_common()}
            by_context[ctx_label] = {
                "context_id": ctx_id,
                "n": len(ctx_results),
                "distribution": dict(ctx_counts),
                "percentages": ctx_pcts
            }

    # Score moyen par tonalité
    avg_confidence = {}
    for label in TONALITY_LABELS:
        scores = [r["score"] for r in valid if r["tonalite"] == label]
        if scores:
            avg_confidence[label] = round(sum(scores) / len(scores), 3)

    # Tonalités secondaires
    secondary_counts = Counter(r.get("secondaire", "unknown") for r in valid if r.get("secondaire") in TONALITY_LABELS)
    secondary_pcts = {k: round(v / len(valid) * 100, 1) for k, v in secondary_counts.most_common()}

    dominant = counts.most_common(1)[0][0] if counts else "unknown"

    return {
        "n_analyzed": total,
        "n_valid": len(valid),
        "n_errors": total - len(valid),
        "model": "claude-haiku-4-5-20251001",
        "method": "claude_batch_api",
        "batch_id": BATCH_ID,
        "normalized": True,
        "tonality": {
            "distribution": dict(counts),
            "percentages": pcts,
            "dominant": dominant,
            "by_context": by_context,
            "avg_confidence": avg_confidence,
            "secondary_distribution": secondary_pcts
        }
    }


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERREUR: ANTHROPIC_API_KEY non définie")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    # Re-traiter les résultats
    results, errors, recovered = process_all_results(client)

    # Agrégation
    aggregated = aggregate(results)

    # Sauvegarder
    output_path = OUTPUT_DIR / "04_tonality_acces_soins_normalized.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(aggregated, f, ensure_ascii=False, indent=2)
    print(f"\nArtefact normalisé sauvegardé : {output_path}")

    # Résultats détaillés complets
    detailed_path = OUTPUT_DIR / "04_tonality_detailed_all.json"
    with open(detailed_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False)
    print(f"Résultats détaillés : {detailed_path}")

    # Résumé
    print(f"\n{'='*60}")
    print(f"RÉSUMÉ NORMALISÉ - Tonalité Accès aux soins")
    print(f"{'='*60}")
    print(f"Analysés : {aggregated['n_analyzed']}")
    print(f"Valides  : {aggregated['n_valid']} ({aggregated['n_valid']/aggregated['n_analyzed']*100:.1f}%)")
    print(f"Erreurs  : {aggregated['n_errors']}")
    print(f"Dominant : {aggregated['tonality']['dominant']}")

    print(f"\nDistribution globale :")
    for label, pct in aggregated["tonality"]["percentages"].items():
        bar = "█" * int(pct / 2)
        print(f"  {label:20s} {bar} {pct}%")

    if aggregated["tonality"].get("by_context"):
        for ctx_label, data in aggregated["tonality"]["by_context"].items():
            print(f"\n  {ctx_label.upper()} (context {data['context_id']}, n={data['n']}) :")
            for label, pct in data["percentages"].items():
                bar = "█" * int(pct / 5)
                print(f"    {label:20s} {bar} {pct}%")


if __name__ == "__main__":
    main()
