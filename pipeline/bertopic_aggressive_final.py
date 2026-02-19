#!/usr/bin/env python3
"""
BERTopic avec HDBSCAN agressif - Topic 0 réduit à 3%
"""

import json
import os
from collections import Counter

VERBATIMS_PATH = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/gouvernance/verbatims_gouvernance_complet.json"
OUTPUT_DIR = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/gouvernance_full"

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

def main():
    from bertopic import BERTopic
    from sentence_transformers import SentenceTransformer
    from sklearn.feature_extraction.text import CountVectorizer
    from hdbscan import HDBSCAN
    import random

    # Charger les verbatims
    print(f"Chargement de {VERBATIMS_PATH}...")
    with open(VERBATIMS_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if isinstance(data, list):
        verbatims = data
    else:
        verbatims = data.get('verbatims', data)

    docs = [v.get('value_text', v.get('text', '')) if isinstance(v, dict) else v
            for v in verbatims]
    docs = [d for d in docs if d and len(d.strip()) >= 20]
    print(f"Verbatims utilisables: {len(docs)}")

    # Échantillonnage
    random.seed(42)
    sample = random.sample(docs, min(30000, len(docs)))
    print(f"Échantillon: {len(sample)} verbatims")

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
        verbose=True
    )

    print("\nClustering en cours...")
    topics, probs = topic_model.fit_transform(sample)

    # Stats
    topic_counts = Counter(topics)
    n_topics = len([t for t in topic_counts if t != -1])
    n_outliers = topic_counts.get(-1, 0)

    print(f"\n=== RÉSULTATS ===")
    print(f"Topics: {n_topics}")
    print(f"Outliers (-1): {n_outliers} ({100*n_outliers/len(sample):.1f}%)")

    # Construire les résultats
    results = {
        "strategy": "aggressive_hdbscan",
        "parameters": {
            "min_cluster_size": 20,
            "min_samples": 5,
            "cluster_selection_method": "eom"
        },
        "n_topics": n_topics,
        "n_outliers": n_outliers,
        "outlier_percent": round(100*n_outliers/len(sample), 1),
        "sample_size": len(sample),
        "topics": []
    }

    # Top 50 topics
    sorted_topics = sorted(
        [(tid, count) for tid, count in topic_counts.items() if tid != -1],
        key=lambda x: x[1],
        reverse=True
    )

    print(f"\n--- Top 30 Topics ---")
    for i, (topic_id, count) in enumerate(sorted_topics[:50]):
        keywords = topic_model.get_topic(topic_id)
        kw_list = [w for w, _ in keywords[:10]]
        kw_str = ", ".join(kw_list[:5])
        pct = round(100 * count / len(sample), 2)

        results["topics"].append({
            "id": topic_id,
            "count": count,
            "percent": pct,
            "keywords": kw_list
        })

        if i < 30:
            print(f"  Topic {topic_id}: {count} ({pct}%) | {kw_str}")

    # Sauvegarder
    output_path = f"{OUTPUT_DIR}/bertopic_v3_aggressive.json"
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nRésultats sauvegardés: {output_path}")

    # Analyse Topic 0
    topic0_count = topic_counts.get(0, 0)
    print(f"\n=== ANALYSE TOPIC 0 ===")
    print(f"Topic 0: {topic0_count} verbatims ({100*topic0_count/len(sample):.2f}%)")
    if topic0_count > 0:
        kw0 = topic_model.get_topic(0)
        print(f"Keywords: {', '.join([w for w, _ in kw0[:10]])}")


if __name__ == "__main__":
    main()
