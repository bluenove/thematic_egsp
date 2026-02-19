#!/usr/bin/env python3
"""
Batch Claude API — Tonalité Prévention (147K verbatims)

Usage:
    python run_batch_prevention.py                   # Soumettre le batch
    python run_batch_prevention.py --batch-id XXX    # Reprendre un batch existant
    python run_batch_prevention.py --dry-run          # Test sans soumission
"""

import json
import os
import sys
import time
import re
import argparse
from pathlib import Path
from collections import Counter

# Config
OUTPUT_DIR = Path(__file__).parent.parent / "output" / "prevention"
VERBATIMS_PATH = OUTPUT_DIR / "verbatims_prevention_complet.json"

TONALITY_LABELS = [
    "revendicatif", "constructif", "pragmatique",
    "témoignage vécu", "inquiétude", "satisfaction",
    "indignation", "factuel"
]

SYSTEM_PROMPT = """Tu es un classificateur de tonalité pour des contributions citoyennes issues d'une consultation publique sur la santé et la protection sociale en France.

Pour chaque verbatim, tu dois identifier la tonalité dominante parmi ces 8 catégories :
- revendicatif : exprime une demande, une revendication, un "il faut"
- constructif : propose une solution, une amélioration concrète
- pragmatique : analyse factuelle, raisonnement coût/bénéfice
- témoignage vécu : partage d'expérience personnelle
- inquiétude : exprime une crainte, une peur pour l'avenir
- satisfaction : exprime un contentement, une reconnaissance
- indignation : exprime une colère, un sentiment d'injustice
- factuel : constat neutre, description sans émotion

Réponds UNIQUEMENT avec un objet JSON contenant :
- "tonalite": la tonalité dominante (un seul mot parmi les 8)
- "score": ta confiance de 0.0 à 1.0
- "secondaire": la 2e tonalité la plus probable

Exemple de réponse :
{"tonalite": "revendicatif", "score": 0.85, "secondaire": "indignation"}"""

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


MAX_BATCH_SIZE = 100000


def submit_batches(verbatims, client, model="claude-haiku-4-5-20251001"):
    """Soumet un ou plusieurs batches (max 100K par batch)."""
    requests = []
    for v in verbatims:
        text = v["value_text"].strip()
        if len(text) < 5:
            continue
        requests.append({
            "custom_id": f"v_{v['id']}_{v['context_id']}",
            "params": {
                "model": model,
                "max_tokens": 100,
                "system": SYSTEM_PROMPT,
                "messages": [{"role": "user", "content": f'Verbatim : "{text}"'}]
            }
        })

    # Découper en chunks de MAX_BATCH_SIZE
    chunks = [requests[i:i + MAX_BATCH_SIZE] for i in range(0, len(requests), MAX_BATCH_SIZE)]
    print(f"  Total requêtes: {len(requests)} -> {len(chunks)} batch(es) (max {MAX_BATCH_SIZE}/batch)")

    batches = []
    for idx, chunk in enumerate(chunks):
        print(f"  Soumission batch {idx + 1}/{len(chunks)}: {len(chunk)} requêtes (modèle: {model})")
        batch = client.messages.batches.create(requests=chunk)
        print(f"    Batch créé: {batch.id}")
        batches.append({"batch_id": batch.id, "n_requests": len(chunk), "index": idx})

    return batches


def poll_batch(batch_id, client, poll_interval=30):
    """Attend la fin du batch."""
    print(f"  Attente du batch {batch_id}...")
    while True:
        batch = client.messages.batches.retrieve(batch_id)
        counts = batch.request_counts
        total = counts.succeeded + counts.errored + counts.expired + counts.canceled
        pct = total / (counts.processing + total) * 100 if (counts.processing + total) > 0 else 0
        print(f"    [{time.strftime('%H:%M:%S')}] {batch.processing_status} | "
              f"OK: {counts.succeeded} | En cours: {counts.processing} | "
              f"Err: {counts.errored} | Progression: {pct:.1f}%")
        if batch.processing_status == "ended":
            return batch
        time.sleep(poll_interval)


def process_results(batch_id, client):
    """Récupère et normalise les résultats."""
    results = []
    errors = 0
    parse_errors = 0

    print(f"  Téléchargement des résultats du batch {batch_id}...")
    for result in client.messages.batches.results(batch_id):
        custom_id = result.custom_id
        parts = custom_id.split("_")
        verbatim_id = parts[1] if len(parts) > 1 else custom_id
        context_id = parts[2] if len(parts) > 2 else "unknown"

        if result.result.type != "succeeded":
            errors += 1
            continue

        text_content = result.result.message.content[0].text if result.result.message.content else ""
        clean = text_content.strip()

        # Nettoyer le markdown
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
                    "tonalite": tonalite,
                    "score": parsed.get("score", 0.5),
                    "secondaire": normalize_label(parsed.get("secondaire")) or "unknown"
                })
            else:
                parse_errors += 1
        else:
            parse_errors += 1

    print(f"  Résultats: {len(results)} OK, {errors} erreurs API, {parse_errors} erreurs parse")
    return results, errors, parse_errors


def aggregate(results):
    """Agrège les résultats par public et par contexte."""
    valid = [r for r in results if r["tonalite"] in TONALITY_LABELS]
    total_valid = len(valid)

    # Distribution globale
    counts = Counter(r["tonalite"] for r in valid)
    pcts = {k: round(v / total_valid * 100, 1) for k, v in counts.most_common()} if total_valid else {}

    # Par contexte
    CONTEXT_LABELS = {
        "393": {"name": "Habitudes santé", "public": "citoyens"},
        "394": {"name": "Santé mentale", "public": "citoyens"},
        "396": {"name": "Vos idées (citoyens)", "public": "citoyens"},
        "437": {"name": "Actions prévention", "public": "professionnels"},
        "439": {"name": "Vos idées (pros)", "public": "professionnels"},
    }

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

    # Par public
    by_public = {}
    for pub in ["citoyens", "professionnels"]:
        pub_ctxs = [cid for cid, info in CONTEXT_LABELS.items() if info["public"] == pub]
        pub_results = [r for r in valid if r["context_id"] in pub_ctxs]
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-id", default=None, help="Reprendre un batch existant")
    parser.add_argument("--dry-run", action="store_true", help="Juste compter, ne pas soumettre")
    args = parser.parse_args()

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERREUR: ANTHROPIC_API_KEY non définie")
        sys.exit(1)

    import anthropic
    client = anthropic.Anthropic(api_key=api_key)

    # Charger les verbatims
    print(f"Chargement des verbatims: {VERBATIMS_PATH}")
    with open(VERBATIMS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_verbatims = []
    for public, vlist in data.items():
        for v in vlist:
            if v.get("value_text") and len(v["value_text"].strip()) >= 5:
                all_verbatims.append(v)

    print(f"  Total verbatims valides: {len(all_verbatims)}")

    if args.dry_run:
        print(f"\n  [DRY RUN] {len(all_verbatims)} requêtes seraient soumises")
        for ctx_id in sorted(set(v["context_id"] for v in all_verbatims)):
            n = sum(1 for v in all_verbatims if v["context_id"] == ctx_id)
            print(f"    Context {ctx_id}: {n}")
        return

    batch_info_path = OUTPUT_DIR / "batch_prevention_info.json"
    batch_ids = []

    # Reprendre un batch spécifique
    if args.batch_id:
        batch_ids = [args.batch_id]
    elif batch_info_path.exists():
        with open(batch_info_path) as f:
            info = json.load(f)
        if "batch_ids" in info:
            batch_ids = [b["batch_id"] for b in info["batch_ids"]]
            print(f"  {len(batch_ids)} batch(es) existant(s) trouvé(s): {batch_ids}")
        elif "batch_id" in info:
            batch_ids = [info["batch_id"]]
            print(f"  Batch existant trouvé: {batch_ids[0]}")

    if not batch_ids:
        # Soumettre nouveau(x) batch(es)
        batches_info = submit_batches(all_verbatims, client)
        batch_ids = [b["batch_id"] for b in batches_info]
        with open(batch_info_path, "w") as f:
            json.dump({
                "batch_ids": batches_info,
                "n_total": len(all_verbatims),
                "theme": "prevention",
                "model": "claude-haiku-4-5-20251001",
                "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }, f, indent=2)

    # Attendre la fin de chaque batch et collecter les résultats
    all_results = []
    total_api_errors = 0
    total_parse_errors = 0

    for i, bid in enumerate(batch_ids):
        print(f"\n  === Batch {i + 1}/{len(batch_ids)}: {bid} ===")
        poll_batch(bid, client, poll_interval=30)
        results, api_errors, parse_errors = process_results(bid, client)
        all_results.extend(results)
        total_api_errors += api_errors
        total_parse_errors += parse_errors
        print(f"  Batch {i + 1}: {len(results)} résultats")

    results = all_results
    print(f"\n  Total combiné: {len(results)} résultats, {total_api_errors} erreurs API, {total_parse_errors} erreurs parse")

    # Sauvegarder les résultats détaillés
    detail_path = OUTPUT_DIR / "04_tonality_detailed_all.json"
    with open(detail_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False)
    print(f"  Détails sauvegardés: {detail_path} ({detail_path.stat().st_size / 1024 / 1024:.1f} MB)")

    # Agréger
    aggregated = aggregate(results)
    agg_path = OUTPUT_DIR / "04_tonality_prevention_normalized.json"
    with open(agg_path, "w", encoding="utf-8") as f:
        json.dump(aggregated, f, ensure_ascii=False, indent=2)
    print(f"  Agrégation sauvegardée: {agg_path}")

    # Résumé
    print(f"\n{'=' * 60}")
    print(f"  RÉSULTATS TONALITÉ — PRÉVENTION")
    print(f"  {aggregated['n_valid']} / {aggregated['n_analyzed']} valides ({aggregated['n_errors']} erreurs)")
    print(f"{'=' * 60}")
    print(f"\n  Distribution globale:")
    for label, pct in aggregated["tonality"]["percentages"].items():
        n = aggregated["tonality"]["distribution"][label]
        bar = "█" * int(pct / 2)
        print(f"    {label:20s} {pct:5.1f}% ({n:>6d}) {bar}")

    if "by_public" in aggregated["tonality"]:
        print(f"\n  Par public:")
        for pub, info in aggregated["tonality"]["by_public"].items():
            print(f"\n    {pub.upper()} (n={info['n']}):")
            for label, pct in info["percentages"].items():
                print(f"      {label:20s} {pct:5.1f}%")

    if "by_context" in aggregated["tonality"]:
        print(f"\n  Par contexte:")
        for ctx_id, info in aggregated["tonality"]["by_context"].items():
            top3 = list(info["percentages"].items())[:3]
            top3_str = ", ".join(f"{k} {v}%" for k, v in top3)
            print(f"    [{ctx_id}] {info['name']} (n={info['n']}): {top3_str}")


if __name__ == "__main__":
    main()
