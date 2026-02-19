#!/usr/bin/env python3
"""
Pipeline de classification de tonalité via Claude Batch API.
Étapes :
  1. Lire les verbatims extraits (JSONL)
  2. Créer le batch de requêtes
  3. Soumettre via Anthropic Batch API
  4. Attendre les résultats
  5. Agréger et produire l'artefact 04_tonality.json
"""

import json
import time
import sys
import os
from pathlib import Path
from collections import Counter

import anthropic

# === CONFIGURATION ===

TONALITY_LABELS = [
    "revendicatif",
    "constructif",
    "pragmatique",
    "témoignage vécu",
    "inquiétude",
    "satisfaction",
    "indignation",
    "factuel"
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

USER_PROMPT_TEMPLATE = "Verbatim : \"{text}\""


def load_verbatims(input_path):
    """Charge les verbatims depuis un fichier JSON."""
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data  # liste de {"id": ..., "value_text": ..., "context_id": ...}


def create_batch_requests(verbatims, model="claude-haiku-4-5-20251001"):
    """Crée les requêtes batch à partir des verbatims."""
    requests = []
    for i, v in enumerate(verbatims):
        text = v["value_text"].strip()
        if len(text) < 5:
            continue
        req = {
            "custom_id": f"v_{v.get('id', i)}_{v.get('context_id', 'unknown')}",
            "params": {
                "model": model,
                "max_tokens": 100,
                "system": SYSTEM_PROMPT,
                "messages": [
                    {"role": "user", "content": USER_PROMPT_TEMPLATE.format(text=text)}
                ]
            }
        }
        requests.append(req)
    return requests


def submit_batch(requests, client):
    """Soumet le batch via l'API Anthropic."""
    print(f"Soumission du batch : {len(requests)} requêtes...")
    batch = client.messages.batches.create(requests=requests)
    print(f"Batch créé : {batch.id}")
    print(f"  Status : {batch.processing_status}")
    return batch


def wait_for_batch(batch_id, client, poll_interval=30):
    """Attend la complétion du batch."""
    print(f"Attente du batch {batch_id}...")
    while True:
        batch = client.messages.batches.retrieve(batch_id)
        status = batch.processing_status
        counts = batch.request_counts

        print(f"  [{time.strftime('%H:%M:%S')}] Status: {status} | "
              f"Succeded: {counts.succeeded}/{counts.processing + counts.succeeded + counts.errored + counts.canceled + counts.expired} | "
              f"Processing: {counts.processing} | "
              f"Errored: {counts.errored}")

        if status == "ended":
            print(f"Batch terminé !")
            print(f"  Succeeded: {counts.succeeded}")
            print(f"  Errored: {counts.errored}")
            print(f"  Expired: {counts.expired}")
            print(f"  Canceled: {counts.canceled}")
            return batch

        time.sleep(poll_interval)


def process_results(batch_id, client):
    """Récupère et traite les résultats du batch."""
    results = []
    errors = 0

    for result in client.messages.batches.results(batch_id):
        custom_id = result.custom_id
        parts = custom_id.split("_")
        verbatim_id = parts[1] if len(parts) > 1 else custom_id
        context_id = parts[2] if len(parts) > 2 else "unknown"

        if result.result.type == "succeeded":
            message = result.result.message
            text_content = message.content[0].text if message.content else ""

            # Parser le JSON de la réponse
            try:
                # Nettoyer la réponse (enlever markdown code blocks si présents)
                clean = text_content.strip()
                if clean.startswith("```"):
                    clean = clean.split("\n", 1)[1] if "\n" in clean else clean[3:]
                    if clean.endswith("```"):
                        clean = clean[:-3]
                    clean = clean.strip()

                parsed = json.loads(clean)
                tonalite = parsed.get("tonalite", "unknown")
                score = parsed.get("score", 0.0)
                secondaire = parsed.get("secondaire", "unknown")

                # Déterminer le segment (citoyens ou pros)
                ctx = str(context_id)
                if ctx in ("361", "362", "396", "397"):
                    public = "citoyens"
                elif ctx in ("439", "440"):
                    public = "professionnels"
                else:
                    public = "unknown"

                results.append({
                    "id": verbatim_id,
                    "context_id": context_id,
                    "public": public,
                    "tonalite": tonalite,
                    "score": score,
                    "secondaire": secondaire
                })
            except (json.JSONDecodeError, KeyError, IndexError) as e:
                errors += 1
                results.append({
                    "id": verbatim_id,
                    "context_id": context_id,
                    "public": "unknown",
                    "tonalite": "parse_error",
                    "score": 0.0,
                    "secondaire": "unknown",
                    "raw": text_content[:200]
                })
        else:
            errors += 1

    print(f"Résultats traités : {len(results)} OK, {errors} erreurs")
    return results


def aggregate_results(results):
    """Agrège les résultats en statistiques."""
    total = len(results)
    valid = [r for r in results if r["tonalite"] not in ("unknown", "parse_error")]

    # Distribution globale
    tonality_counts = Counter(r["tonalite"] for r in valid)
    tonality_pcts = {k: round(v / len(valid) * 100, 1) for k, v in tonality_counts.most_common()}

    # Par public
    by_public = {}
    for public in ("citoyens", "professionnels"):
        pub_results = [r for r in valid if r["public"] == public]
        if pub_results:
            pub_counts = Counter(r["tonalite"] for r in pub_results)
            pub_pcts = {k: round(v / len(pub_results) * 100, 1) for k, v in pub_counts.most_common()}
            by_public[public] = {
                "n": len(pub_results),
                "distribution": dict(pub_counts),
                "percentages": pub_pcts
            }

    # Dominant
    dominant = tonality_counts.most_common(1)[0][0] if tonality_counts else "unknown"

    # Score moyen par tonalité
    score_by_tonality = {}
    for label in TONALITY_LABELS:
        scores = [r["score"] for r in valid if r["tonalite"] == label]
        if scores:
            score_by_tonality[label] = round(sum(scores) / len(scores), 3)

    return {
        "n_analyzed": total,
        "n_valid": len(valid),
        "n_errors": total - len(valid),
        "model": "claude-haiku-4-5-20251001",
        "method": "claude_batch_api",
        "tonality": {
            "distribution": dict(tonality_counts),
            "percentages": tonality_pcts,
            "dominant": dominant,
            "by_public": by_public,
            "avg_confidence": score_by_tonality
        },
        "detailed_results": results[:100]  # Garder un échantillon détaillé
    }


def save_artefact(output_path, data):
    """Sauvegarde l'artefact JSON."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Artefact sauvegardé : {output_path}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Pipeline tonalité Claude Batch")
    parser.add_argument("--input", required=True, help="Fichier JSON des verbatims")
    parser.add_argument("--output", default=None, help="Fichier JSON de sortie")
    parser.add_argument("--batch-id", default=None, help="ID batch existant (pour reprendre)")
    parser.add_argument("--model", default="claude-haiku-4-5-20251001", help="Modèle Claude")
    parser.add_argument("--poll-interval", type=int, default=30, help="Intervalle de polling (sec)")
    parser.add_argument("--dry-run", action="store_true", help="Créer le batch sans soumettre")
    args = parser.parse_args()

    # Client API
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERREUR: ANTHROPIC_API_KEY non définie")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    if args.batch_id:
        # Reprendre un batch existant
        print(f"Reprise du batch {args.batch_id}")
        batch = wait_for_batch(args.batch_id, client, args.poll_interval)
        results = process_results(args.batch_id, client)
    else:
        # Nouveau batch
        verbatims = load_verbatims(args.input)
        print(f"Verbatims chargés : {len(verbatims)}")

        requests = create_batch_requests(verbatims, model=args.model)
        print(f"Requêtes créées : {len(requests)}")

        if args.dry_run:
            # Sauvegarder les requêtes pour inspection
            dry_path = args.input.replace(".json", "_batch_requests.json")
            with open(dry_path, 'w', encoding='utf-8') as f:
                json.dump(requests[:5], f, ensure_ascii=False, indent=2)
            print(f"Dry run : {len(requests)} requêtes préparées, sample sauvé dans {dry_path}")
            return

        batch = submit_batch(requests, client)
        batch = wait_for_batch(batch.id, client, args.poll_interval)
        results = process_results(batch.id, client)

    # Agrégation
    aggregated = aggregate_results(results)

    # Sauvegarde
    output_path = args.output or args.input.replace(".json", "_tonality_results.json")
    save_artefact(output_path, aggregated)

    # Résumé
    print("\n=== RÉSUMÉ ===")
    print(f"Verbatims analysés : {aggregated['n_analyzed']}")
    print(f"Valides : {aggregated['n_valid']}")
    print(f"Tonalité dominante : {aggregated['tonality']['dominant']}")
    print(f"Distribution :")
    for label, pct in aggregated['tonality']['percentages'].items():
        bar = "█" * int(pct / 2)
        print(f"  {label:20s} {bar} {pct}%")


if __name__ == "__main__":
    main()
