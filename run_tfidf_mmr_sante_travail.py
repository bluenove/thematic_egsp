#!/usr/bin/env python3
"""Script standalone TF-IDF + MMR pour Santé au travail."""
import json
import math
import re
import numpy as np
from collections import Counter
from pathlib import Path

# Paths
INPUT_PATH = Path("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/sante_travail/verbatims_sante_travail_complet.json")
OUTPUT_DIR = Path("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/sante_travail_full")

# Config
TFIDF_CONFIG = {
    "min_df": 5,
    "max_df": 0.7,
    "max_features": 500,
    "ngram_range": (1, 3),
}

MMR_CONFIG = {
    "n_select": 10,
    "n_candidates": 0.1,  # 10% du pool
    "mmr_lambda": 0.6,
    "min_length": 50,
    "max_length": 500,
}

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


def simple_tokenize(text):
    """Tokenisation simple sans dépendance lourde."""
    text = text.lower()
    text = re.sub(r'[^\w\sàâäéèêëïîôùûüÿçœæ]', ' ', text)
    tokens = text.split()
    stopwords = {
        'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'à',
        'au', 'aux', 'ce', 'ces', 'il', 'ils', 'elle', 'elles', 'on', 'nous',
        'vous', 'je', 'tu', 'se', 'sa', 'son', 'ses', 'leur', 'leurs', 'qui',
        'que', 'quoi', 'dont', 'où', 'ou', 'ne', 'pas', 'plus', 'pour', 'par',
        'sur', 'avec', 'dans', 'est', 'sont', 'être', 'avoir', 'fait', 'faire',
        'été', 'ai', 'as', 'a', 'avons', 'avez', 'ont', 'suis', 'es', 'sommes',
        'êtes', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'cette', 'tout', 'tous',
        'toute', 'toutes', 'très', 'bien', 'aussi', 'mais', 'car', 'donc', 'si',
        'peut', 'faut', 'doit', 'comme', 'même', 'être', 'y', 'c', 'd', 'l',
        'n', 's', 'qu', 'j', 'm', 't', 'autre', 'autres', 'ça', 'cela',
    }
    return [t for t in tokens if len(t) > 2 and t not in stopwords]


def ngrams(tokens, n):
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def compute_tfidf(verbatims):
    """Calcule TF-IDF."""
    min_df = TFIDF_CONFIG["min_df"]
    max_df_ratio = TFIDF_CONFIG["max_df"]
    max_features = TFIDF_CONFIG["max_features"]
    ngram_min, ngram_max = TFIDF_CONFIG["ngram_range"]

    n_total = len(verbatims)

    # Adapter min_df au volume
    if n_total > 50000:
        min_df = max(min_df, int(n_total * 0.001))
    elif n_total > 10000:
        min_df = max(min_df, int(n_total * 0.002))
    elif n_total > 1000:
        min_df = max(min_df, 5)

    print(f"  TF-IDF params: n_docs={n_total}, min_df={min_df}, max_df={max_df_ratio}")

    # Tokeniser
    docs_tokens = []
    for v in verbatims:
        text = v.get("value_text", "")
        if not text:
            continue
        tokens = simple_tokenize(text)
        all_ngrams = []
        for n in range(ngram_min, ngram_max + 1):
            all_ngrams.extend(ngrams(tokens, n))
        docs_tokens.append(all_ngrams)

    if not docs_tokens:
        return []

    n_docs = len(docs_tokens)
    max_df_count = int(max_df_ratio * n_docs)

    # Document frequency
    df = Counter()
    for doc_ngrams in docs_tokens:
        for ng in set(doc_ngrams):
            df[ng] += 1

    # Filtrer par df
    vocab = {ng for ng, count in df.items() if min_df <= count <= max_df_count}
    print(f"  Vocabulaire filtré: {len(vocab)} termes")

    # TF-IDF
    tfidf_scores = Counter()
    for doc_ngrams in docs_tokens:
        tf = Counter(ng for ng in doc_ngrams if ng in vocab)
        doc_len = len(doc_ngrams) if doc_ngrams else 1
        for ng, count in tf.items():
            tf_val = count / doc_len
            idf_val = math.log(n_docs / (1 + df[ng]))
            tfidf_scores[ng] += tf_val * idf_val

    # Top features
    top = tfidf_scores.most_common(max_features)
    return [{"term": t, "score": round(s, 4)} for t, s in top]


def mmr_selection(embeddings, centroid, n_select, lambda_param=0.6):
    """Maximal Marginal Relevance selection."""
    from sklearn.metrics.pairwise import cosine_similarity

    n_docs = len(embeddings)
    if n_docs <= n_select:
        return list(range(n_docs))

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


def select_verbatims(verbatims, model):
    """Sélectionne les verbatims représentatifs via MMR."""
    from sklearn.metrics.pairwise import cosine_similarity

    n_select = MMR_CONFIG["n_select"]
    n_candidates = MMR_CONFIG["n_candidates"]
    min_len = MMR_CONFIG["min_length"]
    max_len = MMR_CONFIG["max_length"]
    lambda_param = MMR_CONFIG["mmr_lambda"]

    # Filtrer par longueur
    filtered = [
        v for v in verbatims
        if v.get("value_text") and min_len <= len(v["value_text"]) <= max_len
    ]

    if not filtered:
        return []

    print(f"    Après filtre longueur [{min_len}-{max_len}]: {len(filtered)} verbatims")

    # Pool candidats
    if isinstance(n_candidates, float) and 0 < n_candidates < 1:
        actual_n_candidates = max(n_select * 2, int(len(filtered) * n_candidates))
    else:
        actual_n_candidates = int(n_candidates)

    texts = [v["value_text"] for v in filtered]

    # Encoder
    batch_size = 512
    if len(texts) > batch_size:
        print(f"    Encodage par batches ({len(texts)} textes)...")
        all_embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            emb = model.encode(batch, show_progress_bar=False, normalize_embeddings=True)
            all_embeddings.append(np.array(emb))
            if i % 5000 == 0 and i > 0:
                print(f"      ... {i}/{len(texts)} encodés")
        embeddings = np.vstack(all_embeddings)
    else:
        embeddings = np.array(model.encode(texts, show_progress_bar=False, normalize_embeddings=True))

    # Centroïde
    centroid = embeddings.mean(axis=0)

    # Pré-sélection si nécessaire
    if len(filtered) > actual_n_candidates:
        sims = cosine_similarity(embeddings, centroid.reshape(1, -1)).flatten()
        top_indices = np.argsort(sims)[-actual_n_candidates:]
        filtered = [filtered[i] for i in top_indices]
        embeddings = embeddings[top_indices]
        print(f"    Pré-sélection top {actual_n_candidates} par similarité au centroïde")

    # MMR
    selected_indices = mmr_selection(embeddings, centroid, n_select, lambda_param)

    results = []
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


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("  PIPELINE TF-IDF + MMR — SANTÉ AU TRAVAIL")
    print("=" * 60)

    # Charger les verbatims
    print(f"\nChargement: {INPUT_PATH}")
    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_verbatims = []
    for public, vlist in data.items():
        all_verbatims.extend(vlist)
    print(f"  Total: {len(all_verbatims)} verbatims")

    # === STEP 2: TF-IDF ===
    print("\n" + "=" * 60)
    print("  STEP 2 — TF-IDF")
    print("=" * 60)

    tfidf_results = compute_tfidf(all_verbatims)
    print(f"  {len(tfidf_results)} termes extraits")
    print(f"  Top 10:")
    for t in tfidf_results[:10]:
        print(f"    - {t['term']} ({t['score']:.3f})")

    # Sauvegarder TF-IDF
    stats_result = {
        "tfidf_formulations": tfidf_results[:50],
        "n_verbatims_analyzed": len(all_verbatims),
    }
    stats_path = OUTPUT_DIR / "02_statistics.json"
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats_result, f, ensure_ascii=False, indent=2)
    print(f"  Sauvegardé: {stats_path}")

    # === STEP 5: MMR ===
    print("\n" + "=" * 60)
    print("  STEP 5 — Verbatim Selection (MMR)")
    print("=" * 60)

    print(f"  Chargement modèle: {MODEL_NAME}")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(MODEL_NAME)

    selected = {}
    for public in ["citoyens", "professionnels"]:
        verbatims = data.get(public, [])
        if not verbatims:
            selected[public] = []
            continue

        print(f"\n  {public.upper()}: {len(verbatims)} candidats")
        sel = select_verbatims(verbatims, model)
        selected[public] = sel
        print(f"  {len(sel)} verbatims sélectionnés:")
        for s in sel[:3]:
            print(f"    - [{s['similarity_to_centroid']:.3f}] {s['value_text'][:70]}...")

    # Sauvegarder MMR
    mmr_result = {
        "model": MODEL_NAME,
        "params": MMR_CONFIG,
        "selected_verbatims": selected,
    }
    mmr_path = OUTPUT_DIR / "05_verbatim_selection.json"
    with open(mmr_path, "w", encoding="utf-8") as f:
        json.dump(mmr_result, f, ensure_ascii=False, indent=2)
    print(f"\n  Sauvegardé: {mmr_path}")

    print("\n" + "=" * 60)
    print("  TERMINÉ !")
    print("=" * 60)


if __name__ == "__main__":
    main()
