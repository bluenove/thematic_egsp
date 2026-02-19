#!/usr/bin/env python3
"""
BERTopic avec stratégies pour réduire le Topic 0 fourre-tout.

Stratégies testées :
1. min_topic_size très bas (20) pour forcer plus de granularité
2. reduce_outliers() pour réassigner les outliers
3. Hierarchical topics pour subdiviser Topic 0
"""

import json
import os
from collections import Counter

# Chemins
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
    # Formes verbales courantes
    'était', 'étaient', 'été', 'ayant', 'avait', 'avaient',
    'sera', 'seront', 'seraient', 'soit', 'soient',
    # Mots vides spécifiques au corpus
    'etc', 'ex', 'cf', 'via', 'vs'
]

def load_verbatims():
    """Charge les verbatims depuis le fichier JSON."""
    print(f"Chargement de {VERBATIMS_PATH}...")
    with open(VERBATIMS_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if isinstance(data, list):
        verbatims = data
    elif isinstance(data, dict) and 'verbatims' in data:
        verbatims = data['verbatims']
    else:
        raise ValueError("Format de fichier inattendu")

    print(f"  {len(verbatims)} verbatims chargés")
    return verbatims


def run_bertopic_aggressive(docs, sample_size=30000):
    """
    BERTopic avec paramètres agressifs pour réduire Topic 0.

    Stratégie :
    - min_topic_size=20 (très bas)
    - nr_topics="auto" (laisser HDBSCAN décider)
    - reduce_outliers après clustering
    """
    from bertopic import BERTopic
    from sentence_transformers import SentenceTransformer
    from sklearn.feature_extraction.text import CountVectorizer
    from hdbscan import HDBSCAN

    print(f"\n{'='*60}")
    print("STRATÉGIE 1: Paramètres agressifs + reduce_outliers")
    print(f"{'='*60}")

    # Échantillonnage
    import random
    random.seed(42)
    sample = random.sample(docs, min(sample_size, len(docs)))
    print(f"Échantillon: {len(sample)} verbatims")

    # Modèle d'embeddings
    embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

    # Vectorizer avec stopwords
    vectorizer_model = CountVectorizer(
        stop_words=FRENCH_STOPWORDS,
        min_df=5,  # Réduire pour capturer plus de termes
        ngram_range=(1, 2)
    )

    # HDBSCAN avec paramètres plus fins
    hdbscan_model = HDBSCAN(
        min_cluster_size=20,  # Très petit pour plus de granularité
        min_samples=5,        # Permet des clusters moins denses
        metric='euclidean',
        cluster_selection_method='eom',  # Excess of Mass - meilleur pour topics variés
        prediction_data=True
    )

    # BERTopic
    topic_model = BERTopic(
        embedding_model=embedding_model,
        vectorizer_model=vectorizer_model,
        hdbscan_model=hdbscan_model,
        language="french",
        verbose=True,
        calculate_probabilities=True  # Nécessaire pour reduce_outliers
    )

    print("\nClustering en cours...")
    topics, probs = topic_model.fit_transform(sample)

    # Stats avant reduce_outliers
    topic_counts_before = Counter(topics)
    n_outliers_before = topic_counts_before.get(-1, 0)
    n_topics_before = len([t for t in topic_counts_before if t != -1])
    topic0_before = topic_counts_before.get(0, 0)

    print(f"\nAvant reduce_outliers:")
    print(f"  Topics: {n_topics_before}")
    print(f"  Outliers (-1): {n_outliers_before} ({100*n_outliers_before/len(sample):.1f}%)")
    print(f"  Topic 0: {topic0_before} ({100*topic0_before/len(sample):.1f}%)")

    # Reduce outliers - réassigner les outliers au topic le plus proche
    print("\nRéassignation des outliers...")
    new_topics = topic_model.reduce_outliers(sample, topics, strategy="probabilities")

    # Stats après
    topic_counts_after = Counter(new_topics)
    n_outliers_after = topic_counts_after.get(-1, 0)
    topic0_after = topic_counts_after.get(0, 0)

    print(f"\nAprès reduce_outliers:")
    print(f"  Outliers (-1): {n_outliers_after} ({100*n_outliers_after/len(sample):.1f}%)")
    print(f"  Topic 0: {topic0_after} ({100*topic0_after/len(sample):.1f}%)")

    # Mettre à jour les topics
    topic_model.update_topics(sample, topics=new_topics, vectorizer_model=vectorizer_model)

    return topic_model, sample, new_topics


def run_bertopic_hierarchical(docs, sample_size=30000):
    """
    BERTopic avec analyse hiérarchique pour subdiviser Topic 0.
    """
    from bertopic import BERTopic
    from sentence_transformers import SentenceTransformer
    from sklearn.feature_extraction.text import CountVectorizer

    print(f"\n{'='*60}")
    print("STRATÉGIE 2: Analyse hiérarchique")
    print(f"{'='*60}")

    # Échantillonnage
    import random
    random.seed(42)
    sample = random.sample(docs, min(sample_size, len(docs)))
    print(f"Échantillon: {len(sample)} verbatims")

    # Modèles
    embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    vectorizer_model = CountVectorizer(
        stop_words=FRENCH_STOPWORDS,
        min_df=10,
        ngram_range=(1, 2)
    )

    # BERTopic standard
    topic_model = BERTopic(
        embedding_model=embedding_model,
        vectorizer_model=vectorizer_model,
        language="french",
        min_topic_size=30,
        verbose=True
    )

    print("\nClustering initial...")
    topics, _ = topic_model.fit_transform(sample)

    topic_counts = Counter(topics)
    print(f"\nTopics initiaux: {len([t for t in topic_counts if t != -1])}")
    print(f"Topic 0: {topic_counts.get(0, 0)} ({100*topic_counts.get(0, 0)/len(sample):.1f}%)")

    # Analyse hiérarchique
    print("\nConstruction de la hiérarchie des topics...")
    hierarchical_topics = topic_model.hierarchical_topics(sample)

    print(f"\nNiveaux hiérarchiques détectés: {hierarchical_topics['Distance'].nunique()}")

    # Afficher la structure hiérarchique pour Topic 0
    print("\n--- Structure hiérarchique ---")
    # Les topics parents/enfants de Topic 0
    topic0_children = hierarchical_topics[
        (hierarchical_topics['Parent_ID'] == 0) |
        (hierarchical_topics['Topics'].apply(lambda x: 0 in x if isinstance(x, list) else False))
    ]
    if not topic0_children.empty:
        print(topic0_children.head(10).to_string())

    return topic_model, sample, topics, hierarchical_topics


def run_two_stage_clustering(docs, sample_size=30000):
    """
    Stratégie en deux étapes :
    1. Premier clustering
    2. Re-clustering des verbatims de Topic 0 uniquement
    """
    from bertopic import BERTopic
    from sentence_transformers import SentenceTransformer
    from sklearn.feature_extraction.text import CountVectorizer

    print(f"\n{'='*60}")
    print("STRATÉGIE 3: Clustering en deux étapes")
    print(f"{'='*60}")

    # Échantillonnage
    import random
    random.seed(42)
    sample = random.sample(docs, min(sample_size, len(docs)))
    print(f"Échantillon: {len(sample)} verbatims")

    # Modèles
    embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    vectorizer_model = CountVectorizer(
        stop_words=FRENCH_STOPWORDS,
        min_df=10,
        ngram_range=(1, 2)
    )

    # Étape 1: Clustering initial
    print("\nÉtape 1: Clustering initial...")
    topic_model_1 = BERTopic(
        embedding_model=embedding_model,
        vectorizer_model=vectorizer_model,
        language="french",
        min_topic_size=50,
        nr_topics=30,
        verbose=True
    )

    topics_1, _ = topic_model_1.fit_transform(sample)
    topic_counts_1 = Counter(topics_1)

    topic0_count = topic_counts_1.get(0, 0)
    print(f"\nTopic 0: {topic0_count} verbatims ({100*topic0_count/len(sample):.1f}%)")

    # Extraire les verbatims de Topic 0
    topic0_docs = [doc for doc, topic in zip(sample, topics_1) if topic == 0]
    print(f"Verbatims à re-clusterer: {len(topic0_docs)}")

    if len(topic0_docs) > 100:
        # Étape 2: Re-clustering de Topic 0
        print("\nÉtape 2: Re-clustering de Topic 0...")

        vectorizer_model_2 = CountVectorizer(
            stop_words=FRENCH_STOPWORDS,
            min_df=3,  # Plus permissif
            ngram_range=(1, 3)  # Trigrammes pour plus de spécificité
        )

        topic_model_2 = BERTopic(
            embedding_model=embedding_model,
            vectorizer_model=vectorizer_model_2,
            language="french",
            min_topic_size=20,  # Plus fin
            verbose=True
        )

        topics_2, _ = topic_model_2.fit_transform(topic0_docs)
        topic_counts_2 = Counter(topics_2)

        n_subtopics = len([t for t in topic_counts_2 if t != -1])
        print(f"\nSous-topics découverts dans Topic 0: {n_subtopics}")

        # Afficher les sous-topics
        print("\n--- Sous-topics de Topic 0 ---")
        for topic_id in sorted(topic_counts_2.keys()):
            if topic_id == -1:
                continue
            count = topic_counts_2[topic_id]
            keywords = topic_model_2.get_topic(topic_id)
            kw_str = ", ".join([w for w, _ in keywords[:5]])
            print(f"  0.{topic_id}: {count} vb | {kw_str}")

        return topic_model_1, topic_model_2, sample, topic0_docs, topics_1, topics_2

    return topic_model_1, None, sample, [], topics_1, []


def save_results(topic_model, sample, topics, output_path, strategy_name):
    """Sauvegarde les résultats."""
    topic_counts = Counter(topics)
    n_topics = len([t for t in topic_counts if t != -1])

    results = {
        "strategy": strategy_name,
        "n_topics": n_topics,
        "n_outliers": topic_counts.get(-1, 0),
        "sample_size": len(sample),
        "topics": []
    }

    for topic_id in sorted(topic_counts.keys()):
        if topic_id == -1:
            continue

        keywords = topic_model.get_topic(topic_id)
        results["topics"].append({
            "id": topic_id,
            "count": topic_counts[topic_id],
            "percent": round(100 * topic_counts[topic_id] / len(sample), 1),
            "keywords": [w for w, _ in keywords[:10]]
        })

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nRésultats sauvegardés: {output_path}")
    return results


def main():
    # Charger les verbatims
    verbatims_data = load_verbatims()
    docs = [v.get('value_text', v.get('text', '')) if isinstance(v, dict) else v
            for v in verbatims_data]
    docs = [d for d in docs if d and len(d.strip()) >= 20]
    print(f"Verbatims utilisables: {len(docs)}")

    # Stratégie 1: Paramètres agressifs + reduce_outliers
    print("\n" + "="*70)
    print("TEST STRATÉGIE 1: Paramètres agressifs + reduce_outliers")
    print("="*70)

    try:
        model1, sample1, topics1 = run_bertopic_aggressive(docs)
        results1 = save_results(
            model1, sample1, topics1,
            f"{OUTPUT_DIR}/bertopic_strategy1_aggressive.json",
            "aggressive_reduce_outliers"
        )

        # Afficher le top 10
        print("\n--- Top 10 Topics (Stratégie 1) ---")
        for t in results1["topics"][:10]:
            kw = ", ".join(t["keywords"][:5])
            print(f"  Topic {t['id']}: {t['count']} ({t['percent']}%) | {kw}")

    except Exception as e:
        print(f"Erreur Stratégie 1: {e}")
        import traceback
        traceback.print_exc()

    # Stratégie 3: Two-stage clustering
    print("\n" + "="*70)
    print("TEST STRATÉGIE 3: Clustering en deux étapes")
    print("="*70)

    try:
        result = run_two_stage_clustering(docs)
        model1, model2, sample, topic0_docs, topics1, topics2 = result

        if model2:
            # Sauvegarder les sous-topics de Topic 0
            topic_counts_2 = Counter(topics2)
            subtopics = {
                "strategy": "two_stage_topic0_subdivision",
                "original_topic0_size": len(topic0_docs),
                "n_subtopics": len([t for t in topic_counts_2 if t != -1]),
                "subtopics": []
            }

            for topic_id in sorted(topic_counts_2.keys()):
                if topic_id == -1:
                    continue
                keywords = model2.get_topic(topic_id)
                subtopics["subtopics"].append({
                    "id": f"0.{topic_id}",
                    "count": topic_counts_2[topic_id],
                    "percent": round(100 * topic_counts_2[topic_id] / len(topic0_docs), 1),
                    "keywords": [w for w, _ in keywords[:10]]
                })

            output_path = f"{OUTPUT_DIR}/bertopic_strategy3_subtopics.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(subtopics, f, ensure_ascii=False, indent=2)
            print(f"\nSous-topics sauvegardés: {output_path}")

    except Exception as e:
        print(f"Erreur Stratégie 3: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "="*70)
    print("TERMINÉ")
    print("="*70)


if __name__ == "__main__":
    main()
