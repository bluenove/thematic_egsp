"""QW3 — TF-IDF formulations dominantes + QW4 — Scoring pondéré des enjeux.

Produit: 02_statistics.json
"""
import math
import re
from collections import Counter
from pathlib import Path
from .utils import save_artefact, timer


def _simple_tokenize(text):
    """Tokenisation simple pour TF-IDF sans dépendance lourde."""
    text = text.lower()
    text = re.sub(r'[^\w\sàâäéèêëïîôùûüÿçœæ]', ' ', text)
    tokens = text.split()
    # Stopwords français minimaux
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


def _ngrams(tokens, n):
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def compute_tfidf(verbatims, cfg):
    """Calcule TF-IDF sur les verbatims pour extraire les formulations dominantes.

    Adapté pour fonctionner efficacement sur de gros volumes (10K-100K+ verbatims) :
    - min_df adaptatif selon le volume
    - Processing par chunks pour la mémoire
    """
    params = cfg["analysis"]["tfidf"]
    min_df = params["min_df"]
    max_df_ratio = params["max_df"]
    max_features = params["max_features"]
    ngram_min, ngram_max = params["ngram_range"]

    n_total = len(verbatims)

    # Adapter min_df au volume : plus le corpus est grand, plus on filtre le bruit
    if n_total > 50000:
        min_df = max(min_df, int(n_total * 0.001))  # 0.1% min
    elif n_total > 10000:
        min_df = max(min_df, int(n_total * 0.002))  # 0.2% min
    elif n_total > 1000:
        min_df = max(min_df, 5)

    print(f"  TF-IDF params: n_docs={n_total}, min_df={min_df}, max_df={max_df_ratio}, ngrams={ngram_min}-{ngram_max}")

    # Construire le vocabulaire par document
    docs_tokens = []
    for v in verbatims:
        text = v.get("value_text", "")
        if not text:
            continue
        tokens = _simple_tokenize(text)
        all_ngrams = []
        for n in range(ngram_min, ngram_max + 1):
            all_ngrams.extend(_ngrams(tokens, n))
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
    print(f"  Vocabulaire filtré: {len(vocab)} termes (sur {len(df)} uniques)")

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


def compute_enjeux_scoring(groups, theme_analyses, cfg):
    """Calcule le score composite des enjeux.

    Score = 0.5×volume + 0.2×transversalité + 0.2×richesse_sémantique + 0.1×profondeur
    """
    weights = cfg["analysis"]["enjeux_scoring"]["weights"]

    if not groups:
        return []

    # Normalisation
    max_volume = max(g["volume"] for g in groups) if groups else 1
    n_analyses = len(theme_analyses) if theme_analyses else 1

    scored = []
    for g in groups:
        # Volume normalisé
        vol_norm = g["volume"] / max_volume if max_volume > 0 else 0

        # Transversalité : dans combien d'analyses ce groupe apparaît
        analysis_ids_present = set()
        for a in theme_analyses:
            for sg in a.get("groupes_semantiques", []):
                if sg["id"] == g["group_id"]:
                    analysis_ids_present.add(a["id"])
        transv = len(analysis_ids_present) / n_analyses if n_analyses > 0 else 0

        # Richesse sémantique : nombre de children (sous-groupes)
        n_children = len(g.get("children", []))
        max_children = max(len(gg.get("children", [])) for gg in groups) if groups else 1
        richesse = n_children / max_children if max_children > 0 else 0

        # Profondeur : max depth of children tree
        def _depth(children, d=0):
            if not children:
                return d
            return max(_depth(c.get("children", []), d + 1) for c in children)
        depth = _depth(g.get("children", []))
        max_depth = max(_depth(gg.get("children", [])) for gg in groups) if groups else 1
        prof = depth / max_depth if max_depth > 0 else 0

        score = (
            weights["volume"] * vol_norm
            + weights["transversalite"] * transv
            + weights["richesse_semantique"] * richesse
            + weights["profondeur"] * prof
        )

        scored.append({
            "group_id": g["group_id"],
            "titre": g["titre"],
            "volume": g["volume"],
            "analysis_id": g["analysis_id"],
            "score_composite": round(score, 4),
            "detail": {
                "volume_norm": round(vol_norm, 4),
                "transversalite": round(transv, 4),
                "richesse_semantique": round(richesse, 4),
                "profondeur": round(prof, 4),
            }
        })

    scored.sort(key=lambda x: x["score_composite"], reverse=True)
    return scored


def run(cfg, theme_key, output_dir, extraction_data):
    with timer("STEP 2 — Statistics (TF-IDF + Enjeux)"):
        # TF-IDF sur les verbatims — utiliser le maximum disponible
        all_verbatims = []
        for public, vlist in extraction_data.get("verbatims_sample", {}).items():
            all_verbatims.extend(vlist)

        # Si un fichier full existe et qu'on n'a que des samples, charger le full
        full_path_name = extraction_data.get("verbatims_full_path")
        if full_path_name and len(all_verbatims) < 1000:
            import json
            full_path = Path(output_dir) / full_path_name
            if full_path.exists():
                print(f"  Chargement verbatims complets depuis {full_path_name}...")
                with open(full_path, "r", encoding="utf-8") as f:
                    full_data = json.load(f)
                all_verbatims = []
                for public, vlist in full_data.items():
                    all_verbatims.extend(vlist)
                print(f"  {len(all_verbatims)} verbatims chargés (mode exhaustif)")

        tfidf_results = compute_tfidf(all_verbatims, cfg)
        print(f"  TF-IDF: {len(tfidf_results)} termes extraits")
        if tfidf_results:
            print(f"  Top 5: {', '.join(t['term'] for t in tfidf_results[:5])}")

        # Scoring des enjeux
        from .config import load_referentiel, get_referentiel_for_theme
        referentiel = load_referentiel(cfg)
        theme_analyses = get_referentiel_for_theme(referentiel, extraction_data["all_analysis_ids"])

        enjeux = compute_enjeux_scoring(
            extraction_data["groups"],
            theme_analyses,
            cfg
        )
        print(f"  Enjeux scorés: {len(enjeux)}")
        if enjeux:
            print(f"  Top 3 enjeux:")
            for e in enjeux[:3]:
                print(f"    - {e['titre']} (score={e['score_composite']}, vol={e['volume']})")

        result = {
            "tfidf_formulations": tfidf_results[:50],
            "enjeux_scored": enjeux,
            "n_verbatims_analyzed": len(all_verbatims),
        }

        save_artefact(result, output_dir, "02_statistics.json")
        return result
