"""QW5 — Pipeline hybride de classification de tonalité.

Deux modes :
1. Claude Batch API (exhaustif) — si ANTHROPIC_API_KEY disponible et full_extraction
2. Modèles locaux (fallback) — DistilCamemBERT sentiment + zero-shot NLI

Produit: 04_tonality.json
"""
import json
import os
from pathlib import Path
from collections import Counter
from .utils import save_artefact, timer


# ============================================================
# MODE 1 : Claude Batch API (exhaustif)
# ============================================================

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


def _normalize_label(label):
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


def _run_claude_batch(all_verbatims, cfg, output_dir):
    """Lance un batch Claude API pour classifier la tonalité de TOUS les verbatims."""
    import anthropic
    import time
    import re

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None

    model = cfg.get("models", {}).get("claude_batch", {}).get("name", "claude-haiku-4-5-20251001")
    poll_interval = cfg.get("models", {}).get("claude_batch", {}).get("poll_interval", 30)

    client = anthropic.Anthropic(api_key=api_key)

    # Vérifier s'il y a un batch existant à reprendre
    batch_info_path = Path(output_dir) / "batch_info.json"
    batch_id = None
    if batch_info_path.exists():
        with open(batch_info_path) as f:
            info = json.load(f)
        batch_id = info.get("batch_id")
        # Vérifier si le batch est terminé
        try:
            batch = client.messages.batches.retrieve(batch_id)
            if batch.processing_status == "ended":
                print(f"  Batch existant terminé: {batch_id}")
            else:
                print(f"  Batch existant en cours: {batch_id} ({batch.processing_status})")
        except Exception:
            batch_id = None

    if not batch_id:
        # Créer un nouveau batch
        requests = []
        for v in all_verbatims:
            text = v["value_text"].strip()
            if len(text) < 5:
                continue
            requests.append({
                "custom_id": f"v_{v.get('id', 'x')}_{v.get('context_id', 'x')}",
                "params": {
                    "model": model,
                    "max_tokens": 100,
                    "system": SYSTEM_PROMPT,
                    "messages": [{"role": "user", "content": f'Verbatim : "{text}"'}]
                }
            })

        print(f"  Soumission batch Claude: {len(requests)} requêtes (modèle: {model})...")
        batch = client.messages.batches.create(requests=requests)
        batch_id = batch.id
        print(f"  Batch créé: {batch_id}")

        # Sauvegarder l'ID
        with open(batch_info_path, "w") as f:
            json.dump({"batch_id": batch_id, "n_requests": len(requests), "model": model}, f, indent=2)

    # Attendre la fin du batch
    print(f"  Attente du batch {batch_id}...")
    while True:
        batch = client.messages.batches.retrieve(batch_id)
        counts = batch.request_counts
        print(f"    [{time.strftime('%H:%M:%S')}] {batch.processing_status} | "
              f"OK: {counts.succeeded} | Processing: {counts.processing} | Err: {counts.errored}")
        if batch.processing_status == "ended":
            break
        time.sleep(poll_interval)

    # Récupérer et normaliser les résultats
    results = []
    errors = 0
    for result in client.messages.batches.results(batch_id):
        custom_id = result.custom_id
        parts = custom_id.split("_")
        verbatim_id = parts[1] if len(parts) > 1 else custom_id
        context_id = parts[2] if len(parts) > 2 else "unknown"

        if result.result.type == "succeeded":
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
                tonalite = _normalize_label(parsed.get("tonalite"))
                if tonalite:
                    results.append({
                        "id": verbatim_id,
                        "context_id": context_id,
                        "tonalite": tonalite,
                        "score": parsed.get("score", 0.5),
                        "secondaire": _normalize_label(parsed.get("secondaire")) or "unknown"
                    })
                else:
                    errors += 1
            else:
                errors += 1
        else:
            errors += 1

    print(f"  Batch résultats: {len(results)} OK, {errors} erreurs")
    return results


def _aggregate_batch_results(results, db_cfg):
    """Agrège les résultats du batch Claude."""
    valid = [r for r in results if r["tonalite"] in TONALITY_LABELS]
    total = len(results)

    counts = Counter(r["tonalite"] for r in valid)
    total_valid = sum(counts.values()) or 1
    pcts = {k: round(v / total_valid * 100, 1) for k, v in counts.most_common()}

    # Par segment (citoyens vs pros via context_id ranges)
    cit_range = db_cfg.get("context_ids_citoyens_range", [344, 397])
    pro_range = db_cfg.get("context_ids_pros_range", [398, 440])
    by_public = {}
    for label, ctx_min, ctx_max in [("citoyens", *cit_range), ("professionnels", *pro_range)]:
        pub_results = [r for r in valid if ctx_min <= int(r["context_id"]) <= ctx_max]
        if pub_results:
            pub_counts = Counter(r["tonalite"] for r in pub_results)
            pub_total = sum(pub_counts.values()) or 1
            by_public[label] = {
                "n": len(pub_results),
                "distribution": dict(pub_counts),
                "percentages": {k: round(v / pub_total * 100, 1) for k, v in pub_counts.most_common()},
            }

    # Par contexte spécifique
    by_context = {}
    context_ids_seen = set(r["context_id"] for r in valid)
    for ctx_id in sorted(context_ids_seen):
        ctx_results = [r for r in valid if r["context_id"] == ctx_id]
        if len(ctx_results) >= 10:
            ctx_counts = Counter(r["tonalite"] for r in ctx_results)
            ctx_total = sum(ctx_counts.values()) or 1
            by_context[ctx_id] = {
                "n": len(ctx_results),
                "distribution": dict(ctx_counts),
                "percentages": {k: round(v / ctx_total * 100, 1) for k, v in ctx_counts.most_common()},
            }

    # Confiance moyenne
    avg_confidence = {}
    for label in TONALITY_LABELS:
        scores = [r["score"] for r in valid if r["tonalite"] == label]
        if scores:
            avg_confidence[label] = round(sum(scores) / len(scores), 3)

    dominant = counts.most_common(1)[0][0] if counts else None

    return {
        "n_analyzed": total,
        "n_valid": len(valid),
        "n_errors": total - len(valid),
        "method": "claude_batch_api",
        "model": "claude-haiku-4-5-20251001",
        "tonality": {
            "distribution": dict(counts),
            "percentages": pcts,
            "dominant": dominant,
            "by_public": by_public,
            "by_context": by_context,
            "avg_confidence": avg_confidence,
        },
        "detailed_sample": results[:100],
    }


# ============================================================
# MODE 2 : Modèles locaux (fallback)
# ============================================================

def _load_sentiment_pipeline():
    from transformers import pipeline
    return pipeline(
        "text-classification",
        model="cmarkea/distilcamembert-base-sentiment",
        top_k=3,
        truncation=True,
        max_length=512,
    )


def _load_zeroshot_pipeline():
    from transformers import pipeline
    return pipeline(
        "zero-shot-classification",
        model="cmarkea/distilcamembert-base-nli",
        truncation=True,
        max_length=512,
    )


def _classify_batch(pipe, texts, batch_size=32):
    results = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        batch = [t[:512] if t else "." for t in batch]
        try:
            preds = pipe(batch)
            results.extend(preds)
        except Exception as e:
            print(f"  Erreur batch {i}: {e}")
            results.extend([None] * len(batch))
    return results


def _zeroshot_batch(pipe, texts, labels, hypothesis_template, batch_size=16):
    results = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        batch = [t[:512] if t else "." for t in batch]
        for text in batch:
            try:
                pred = pipe(
                    text,
                    candidate_labels=labels,
                    hypothesis_template=hypothesis_template,
                )
                results.append(pred)
            except Exception as e:
                print(f"  Erreur zero-shot: {e}")
                results.append(None)
    return results


def _run_local_models(all_verbatims, cfg):
    """Fallback : classification locale par DistilCamemBERT."""
    params = cfg["analysis"]["tonality"]
    sample_size = params["sample_size"]
    model_cfg = cfg["models"]

    if len(all_verbatims) > sample_size:
        import random
        random.seed(42)
        all_verbatims = random.sample(all_verbatims, sample_size)

    print(f"  Mode local — {len(all_verbatims)} verbatims (sample)")
    texts = [v["value_text"] for v in all_verbatims]

    # Sentiment
    print("  Chargement modèle sentiment...")
    sent_pipe = _load_sentiment_pipeline()
    sent_results = _classify_batch(sent_pipe, texts, model_cfg["sentiment"]["batch_size"])

    sentiment_counts = Counter()
    sentiment_by_public = {"citoyens": Counter(), "professionnels": Counter()}
    for v, pred in zip(all_verbatims, sent_results):
        if pred:
            top_label = pred[0]["label"] if isinstance(pred, list) else pred["label"]
            sentiment_counts[top_label] += 1
            sentiment_by_public[v["public"]][top_label] += 1

    del sent_pipe
    import gc; gc.collect()

    # Zero-shot tonalité
    labels = model_cfg["zero_shot"]["labels"]
    hypothesis = model_cfg["zero_shot"]["hypothesis_template"]

    print("  Chargement modèle zero-shot NLI...")
    zs_pipe = _load_zeroshot_pipeline()
    zs_results = _zeroshot_batch(zs_pipe, texts, labels, hypothesis, model_cfg["zero_shot"]["batch_size"])

    tonality_counts = Counter()
    tonality_by_public = {"citoyens": Counter(), "professionnels": Counter()}
    detailed_results = []

    for v, pred in zip(all_verbatims, zs_results):
        if pred:
            top_label = pred["labels"][0]
            top_score = pred["scores"][0]
            tonality_counts[top_label] += 1
            tonality_by_public[v["public"]][top_label] += 1
            detailed_results.append({
                "id": v.get("id"),
                "public": v["public"],
                "text_preview": v["value_text"][:100],
                "tonality_top": top_label,
                "tonality_score": round(top_score, 4),
            })

    del zs_pipe
    gc.collect()

    total = sum(tonality_counts.values()) or 1
    tonality_pcts = {k: round(v / total * 100, 1) for k, v in tonality_counts.most_common()}

    return {
        "n_analyzed": len(all_verbatims),
        "method": "local_distilcamembert",
        "sentiment": {
            "distribution": dict(sentiment_counts),
            "by_public": {k: dict(v) for k, v in sentiment_by_public.items()},
        },
        "tonality": {
            "distribution": dict(tonality_counts),
            "percentages": tonality_pcts,
            "by_public": {k: dict(v) for k, v in tonality_by_public.items()},
            "dominant": tonality_counts.most_common(1)[0][0] if tonality_counts else None,
        },
        "detailed_sample": detailed_results[:30],
    }


# ============================================================
# ORCHESTRATION
# ============================================================

def run(cfg, theme_key, output_dir, extraction_data):
    with timer("STEP 4 — Tonality"):
        # Collecter tous les verbatims
        all_verbatims = []
        for public, vlist in extraction_data.get("verbatims_sample", {}).items():
            for v in vlist:
                if v.get("value_text") and len(v["value_text"]) > 5:
                    all_verbatims.append({**v, "public": public})

        print(f"  Verbatims disponibles: {len(all_verbatims)}")

        if not all_verbatims:
            result = {"status": "no_verbatims", "tonality": {}}
            save_artefact(result, output_dir, "04_tonality.json")
            return result

        # Vérifier si un résultat batch normalisé existe déjà
        normalized_path = Path(output_dir) / "04_tonality_normalized.json"
        if normalized_path.exists():
            print(f"  Résultat batch normalisé existant trouvé: {normalized_path.name}")
            with open(normalized_path) as f:
                result = json.load(f)
            print(f"  -> {result.get('n_valid', '?')} verbatims, dominant: {result.get('tonality', {}).get('dominant', '?')}")
            return result

        # Décider du mode : Claude Batch si API dispo ET volume > seuil
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        use_claude = api_key and len(all_verbatims) > 500

        if use_claude:
            print(f"  Mode Claude Batch API ({len(all_verbatims)} verbatims)...")
            batch_results = _run_claude_batch(all_verbatims, cfg, output_dir)
            if batch_results:
                db_cfg = cfg.get("database", {})
                result = _aggregate_batch_results(batch_results, db_cfg)
                save_artefact(result, output_dir, "04_tonality.json")
                return result
            else:
                print("  Batch Claude échoué, fallback sur modèles locaux...")

        # Fallback : modèles locaux
        result = _run_local_models(all_verbatims, cfg)
        save_artefact(result, output_dir, "04_tonality.json")
        return result
