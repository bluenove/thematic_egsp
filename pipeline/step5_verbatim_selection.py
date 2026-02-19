"""QW1 — Sélection de verbatims par centroïde + MMR.

Utilise sentence-transformers pour calculer les embeddings,
puis sélectionne les verbatims les plus représentatifs et diversifiés.

Produit: 05_verbatim_selection.json
"""
import numpy as np
from .utils import save_artefact, timer


def _mmr_selection(embeddings, centroid, n_select, lambda_param=0.6):
    """Maximal Marginal Relevance selection.

    Score = lambda * similarity(doc, centroid) - (1-lambda) * max_similarity(doc, selected)
    """
    from sklearn.metrics.pairwise import cosine_similarity

    n_docs = len(embeddings)
    if n_docs <= n_select:
        return list(range(n_docs))

    # Similarité avec le centroïde
    sim_to_centroid = cosine_similarity(embeddings, centroid.reshape(1, -1)).flatten()

    selected = []
    candidates = list(range(n_docs))

    # Premier : plus proche du centroïde
    first = int(np.argmax(sim_to_centroid))
    selected.append(first)
    candidates.remove(first)

    while len(selected) < n_select and candidates:
        best_score = -float("inf")
        best_idx = candidates[0]

        selected_embeddings = embeddings[selected]

        for idx in candidates:
            relevance = sim_to_centroid[idx]
            sim_to_selected = cosine_similarity(
                embeddings[idx].reshape(1, -1),
                selected_embeddings
            ).max()
            score = lambda_param * relevance - (1 - lambda_param) * sim_to_selected
            if score > best_score:
                best_score = score
                best_idx = idx

        selected.append(best_idx)
        candidates.remove(best_idx)

    return selected


def _select_for_segment(verbatims, model, n_candidates, n_select, lambda_param, min_len, max_len):
    """Sélectionne les meilleurs verbatims pour un segment.

    Stratégie pour gros volumes (> n_candidates) :
    1. Filtrer par longueur
    2. Encoder TOUS les verbatims filtrés (par batch)
    3. Calculer le centroïde sur l'ensemble complet (représentativité réelle)
    4. Pré-sélectionner les n_candidates plus proches du centroïde
    5. Appliquer MMR sur ce pool restreint
    """
    # Filtrer par longueur
    filtered = [
        v for v in verbatims
        if v.get("value_text") and min_len <= len(v["value_text"]) <= max_len
    ]

    if not filtered:
        return []

    print(f"    Après filtre longueur [{min_len}-{max_len}]: {len(filtered)} verbatims")

    # n_candidates peut être un ratio (0 < x < 1) ou un nombre absolu
    if isinstance(n_candidates, float) and 0 < n_candidates < 1:
        actual_n_candidates = max(n_select * 2, int(len(filtered) * n_candidates))
        print(f"    Pool MMR: {n_candidates*100:.0f}% de {len(filtered)} = {actual_n_candidates} candidats")
    else:
        actual_n_candidates = int(n_candidates)

    texts = [v["value_text"] for v in filtered]

    # Encoder tous les textes (par batch pour la mémoire)
    batch_size = 512
    if len(texts) > batch_size:
        print(f"    Encodage par batches ({len(texts)} textes)...")
        all_embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            emb = model.encode(batch, show_progress_bar=False, normalize_embeddings=True)
            all_embeddings.append(np.array(emb))
        embeddings = np.vstack(all_embeddings)
    else:
        embeddings = np.array(model.encode(texts, show_progress_bar=False, normalize_embeddings=True))

    # Centroïde calculé sur TOUS les verbatims (pas juste un sample)
    centroid = embeddings.mean(axis=0)

    # Si trop de candidats, pré-sélectionner les plus proches du centroïde
    if len(filtered) > actual_n_candidates:
        from sklearn.metrics.pairwise import cosine_similarity as cos_sim
        sims = cos_sim(embeddings, centroid.reshape(1, -1)).flatten()
        top_indices = np.argsort(sims)[-actual_n_candidates:]
        filtered = [filtered[i] for i in top_indices]
        embeddings = embeddings[top_indices]
        print(f"    Pré-sélection top {actual_n_candidates} par similarité au centroïde")

    # MMR
    selected_indices = _mmr_selection(embeddings, centroid, n_select, lambda_param)

    results = []
    from sklearn.metrics.pairwise import cosine_similarity
    for idx in selected_indices:
        sim = float(cosine_similarity(
            embeddings[idx].reshape(1, -1),
            centroid.reshape(1, -1)
        )[0, 0])
        results.append({
            "id": filtered[idx].get("id"),
            "value_text": filtered[idx]["value_text"],
            "context_id": filtered[idx].get("context_id"),
            "similarity_to_centroid": round(sim, 4),
            "length": len(filtered[idx]["value_text"]),
        })

    return results


def run(cfg, theme_key, output_dir, extraction_data):
    with timer("STEP 5 — Verbatim selection (Centroid + MMR)"):
        params = cfg["analysis"]["verbatim_selection"]
        model_name = cfg["models"]["embeddings"]["name"]

        print(f"  Chargement modèle embeddings: {model_name}")
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(model_name)

        selected = {}
        for public in ["citoyens", "professionnels"]:
            verbatims = extraction_data.get("verbatims_sample", {}).get(public, [])
            if not verbatims:
                print(f"  {public}: aucun verbatim disponible")
                selected[public] = []
                continue

            print(f"  {public}: {len(verbatims)} candidats")
            sel = _select_for_segment(
                verbatims,
                model,
                n_candidates=params["n_candidates"],
                n_select=params["n_select"],
                lambda_param=params["mmr_lambda"],
                min_len=params["min_length"],
                max_len=params["max_length"],
            )
            selected[public] = sel
            print(f"  {public}: {len(sel)} verbatims sélectionnés")
            for s in sel[:3]:
                print(f"    - [{s['similarity_to_centroid']:.3f}] {s['value_text'][:80]}...")

        result = {
            "model": model_name,
            "params": params,
            "selected_verbatims": selected,
        }

        save_artefact(result, output_dir, "05_verbatim_selection.json")
        return result
