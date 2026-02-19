#!/usr/bin/env python3
"""
BERTopic aggressive sur toutes les thématiques.
Méthode validée : HDBSCAN avec min_cluster_size=20, min_samples=5
"""

import json
import os
from collections import Counter
import sys

BASE_DIR = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102"

# Thématiques à traiter
THEMES = [
    "acces_soins",
    "prevention",
    "sante_travail",
    "financement",
    "efficience",
    "sante_mentale",
    "environnement",
    "innovation",
    "conditions_travail",
    "risques_prevoyance",
    "handicap"
]

# Stopwords français étendus
FRENCH_STOPWORDS = [
    'le', 'la', 'les', 'de', 'des', 'du', 'un', 'une', 'et', 'en', 'à', 'au', 'aux',
    'pour', 'par', 'sur', 'avec', 'dans', 'ce', 'cette', 'ces', 'que', 'qui', 'dont',
    'où', 'quand', 'si', 'ne', 'pas', 'plus', 'moins', 'très', 'bien', 'tout', 'tous',
    'toute', 'toutes', 'être', 'avoir', 'faire', 'dit', 'fait', 'peut', 'doit',
    'sont', 'est', 'a', 'ont', 'il', 'elle', 'ils', 'elles', 'nous', 'vous', 'je',
    'tu', 'on', 'se', 'son', 'sa', 'ses', 'leur', 'leurs', 'notre', 'votre', 'nos', 'vos',
    'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'aussi', 'même', 'comme', 'car', 'mais',
    'ou', 'donc', 'ni', 'puis', 'ainsi', 'entre', 'vers', 'chez', 'sans', 'sous',
    'avant', 'après', 'depuis', 'pendant', 'contre', 'lors', 'dès', 'hors',
    'y', 'là', 'ci', 'ça', 'cela', 'ceci', 'celle', 'celles', 'celui', 'ceux',
    'chaque', 'quelque', 'quelques', 'aucun', 'aucune', 'autre', 'autres',
    'peu', 'beaucoup', 'trop', 'assez', 'tant', 'tel', 'telle', 'tels', 'telles',
    'rien', 'personne', 'jamais', 'toujours', 'souvent', 'parfois', 'encore',
    'déjà', 'maintenant', 'alors', 'donc', 'ensuite', 'enfin', 'surtout',
    'vraiment', 'plutôt', 'notamment', 'également', 'cependant', 'pourtant',
    'néanmoins', 'toutefois', 'quoi', 'comment', 'pourquoi', 'combien',
    'faut', 'falloir', 'pouvoir', 'vouloir', 'devoir', 'savoir', 'voir',
    'devrait', 'pourrait', 'serait', 'aurait', 'ferait',
    'était', 'étaient', 'été', 'ayant', 'avait', 'avaient',
    'sera', 'seront', 'seraient', 'soit', 'soient',
    'etc', 'ex', 'cf', 'via', 'vs'
]


def load_verbatims(theme):
    """Charge les verbatims d'une thématique."""
    path = f"{BASE_DIR}/output/{theme}/verbatims_{theme}_complet.json"
    if not os.path.exists(path):
        print(f"  ERREUR: Fichier non trouvé: {path}")
        return None

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Gestion des différents formats de fichiers
    verbatims = []

    if isinstance(data, list):
        # Format liste directe
        verbatims = data
    elif isinstance(data, dict):
        # Format avec citoyens/professionnels séparés
        if 'citoyens' in data:
            verbatims.extend(data.get('citoyens', []))
        if 'professionnels' in data:
            verbatims.extend(data.get('professionnels', []))
        # Format avec 'verbatims'
        if 'verbatims' in data:
            verbatims.extend(data.get('verbatims', []))
        # Si toujours vide, essayer les valeurs du dict
        if not verbatims and not any(k in data for k in ['citoyens', 'professionnels', 'verbatims']):
            verbatims = list(data.values()) if all(isinstance(v, dict) for v in data.values()) else []

    # Extraire le texte
    docs = []
    for v in verbatims:
        if isinstance(v, dict):
            text = v.get('value_text', v.get('text', ''))
        elif isinstance(v, str):
            text = v
        else:
            continue
        if text and isinstance(text, str) and len(text.strip()) >= 20:
            docs.append(text)

    return docs


def run_bertopic(theme, docs, sample_size=30000):
    """Lance BERTopic aggressive sur une thématique."""
    from bertopic import BERTopic
    from sentence_transformers import SentenceTransformer
    from sklearn.feature_extraction.text import CountVectorizer
    from hdbscan import HDBSCAN
    import random

    # Échantillonnage
    random.seed(42)
    sample = random.sample(docs, min(sample_size, len(docs)))

    # Modèles
    embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

    vectorizer_model = CountVectorizer(
        stop_words=FRENCH_STOPWORDS,
        min_df=5,
        ngram_range=(1, 2)
    )

    hdbscan_model = HDBSCAN(
        min_cluster_size=20,
        min_samples=5,
        metric='euclidean',
        cluster_selection_method='eom',
        prediction_data=True
    )

    topic_model = BERTopic(
        embedding_model=embedding_model,
        vectorizer_model=vectorizer_model,
        hdbscan_model=hdbscan_model,
        language="french",
        verbose=False
    )

    topics, _ = topic_model.fit_transform(sample)

    # Stats
    topic_counts = Counter(topics)
    n_topics = len([t for t in topic_counts if t != -1])
    n_outliers = topic_counts.get(-1, 0)

    # Construire les résultats
    results = {
        "theme": theme,
        "strategy": "aggressive_hdbscan",
        "parameters": {
            "min_cluster_size": 20,
            "min_samples": 5,
            "cluster_selection_method": "eom"
        },
        "n_topics": n_topics,
        "n_outliers": n_outliers,
        "outlier_percent": round(100*n_outliers/len(sample), 1),
        "total_verbatims": len(docs),
        "sample_size": len(sample),
        "topics": []
    }

    # Tous les topics triés par taille
    sorted_topics = sorted(
        [(tid, count) for tid, count in topic_counts.items() if tid != -1],
        key=lambda x: x[1],
        reverse=True
    )

    for topic_id, count in sorted_topics[:50]:
        keywords = topic_model.get_topic(topic_id)
        kw_list = [w for w, _ in keywords[:10]]
        pct = round(100 * count / len(sample), 2)

        results["topics"].append({
            "id": topic_id,
            "count": count,
            "percent": pct,
            "keywords": kw_list
        })

    return results


def process_theme(theme):
    """Traite une thématique complète."""
    print(f"\n{'='*60}")
    print(f"THÉMATIQUE: {theme.upper()}")
    print(f"{'='*60}")

    # Charger les verbatims
    print(f"Chargement des verbatims...")
    docs = load_verbatims(theme)
    if docs is None:
        return None

    print(f"  {len(docs)} verbatims chargés")

    # BERTopic
    print(f"Lancement BERTopic...")
    results = run_bertopic(theme, docs)

    print(f"  Topics: {results['n_topics']}")
    print(f"  Outliers: {results['n_outliers']} ({results['outlier_percent']}%)")
    print(f"  Topic 0: {results['topics'][0]['count']} ({results['topics'][0]['percent']}%)")

    # Top 10 topics
    print(f"\n  Top 10 topics:")
    for t in results['topics'][:10]:
        kw = ", ".join(t['keywords'][:4])
        print(f"    #{t['id']}: {t['count']} ({t['percent']}%) | {kw}")

    # Sauvegarder
    output_dir = f"{BASE_DIR}/output/{theme}_full"
    os.makedirs(output_dir, exist_ok=True)
    output_path = f"{output_dir}/bertopic_results.json"

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n  Sauvegardé: {output_path}")

    return results


def main():
    print("="*60)
    print("BERTopic AGGRESSIVE - Toutes thématiques")
    print("="*60)

    # Filtrer les thèmes si argument passé
    themes_to_process = THEMES
    if len(sys.argv) > 1:
        themes_to_process = [t for t in sys.argv[1:] if t in THEMES]
        if not themes_to_process:
            print(f"Thèmes valides: {', '.join(THEMES)}")
            return

    all_results = {}

    for theme in themes_to_process:
        try:
            results = process_theme(theme)
            if results:
                all_results[theme] = {
                    "n_topics": results["n_topics"],
                    "n_outliers": results["n_outliers"],
                    "outlier_pct": results["outlier_percent"],
                    "topic0_pct": results["topics"][0]["percent"] if results["topics"] else 0,
                    "total_verbatims": results["total_verbatims"]
                }
        except Exception as e:
            print(f"  ERREUR: {e}")
            import traceback
            traceback.print_exc()

    # Résumé
    print("\n" + "="*60)
    print("RÉSUMÉ")
    print("="*60)
    print(f"{'Thème':<20} {'Verbatims':>10} {'Topics':>8} {'Topic0%':>8} {'Outliers%':>10}")
    print("-"*60)
    for theme, stats in all_results.items():
        print(f"{theme:<20} {stats['total_verbatims']:>10} {stats['n_topics']:>8} {stats['topic0_pct']:>7.1f}% {stats['outlier_pct']:>9.1f}%")


if __name__ == "__main__":
    main()
