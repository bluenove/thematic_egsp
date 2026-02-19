#!/usr/bin/env python3
"""
Calcul TF-IDF pour la thématique Conditions de Travail (pros uniquement)
"""

import json
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# Fichiers extraits par MCP
FILES = [
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203470537.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203477816.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203482369.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203484586.txt",
]

# Stopwords français enrichis
STOPWORDS_FR = {
    'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'à', 'au', 'aux',
    'ce', 'ces', 'cette', 'que', 'qui', 'quoi', 'dont', 'où', 'pour', 'par', 'sur',
    'avec', 'sans', 'dans', 'mais', 'ou', 'donc', 'ni', 'car', 'ne', 'pas', 'plus',
    'est', 'sont', 'être', 'avoir', 'fait', 'faire', 'il', 'elle', 'ils', 'elles',
    'nous', 'vous', 'je', 'tu', 'on', 'se', 'son', 'sa', 'ses', 'leur', 'leurs',
    'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'notre', 'votre', 'tout', 'tous', 'toutes',
    'très', 'bien', 'aussi', 'même', 'comme', 'peu', 'trop', 'entre', 'peut', 'si',
    'y', 'c', 'd', 'j', 'l', 'm', 'n', 's', 't', 'qu', 'ai', 'as', 'a', 'avons', 'avez', 'ont',
    'suis', 'es', 'sommes', 'êtes', 'été', 'étant', 'sera', 'serait', 'seraient',
    'faut', 'doit', 'peut', 'veut', 'va', 'vont', 'ça', 'cela', 'celui', 'celle',
    'ceux', 'celles', 'ci', 'là', 'ici', 'alors', 'encore', 'toujours', 'jamais',
    'rien', 'autre', 'autres', 'chaque', 'quelque', 'quelques', 'plusieurs', 'certains',
    'certaines', 'certain', 'certaine', 'quand', 'comment', 'pourquoi', 'parce',
    'car', 'soit', 'depuis', 'avant', 'après', 'vers', 'chez', 'sous', 'tant',
    'fois', 'déjà', 'non', 'oui', 'vraiment', 'beaucoup', 'etc', 'exemple', 'niveau',
    'notamment', 'ainsi', 'afin', 'travers', 'via', 'lors', 'face', 'vis', 'voire',
    'concernant', 'devrait', 'pourraient', 'devant', 'parfois', 'souvent',
}

def load_verbatims_from_file(filepath):
    """Charge les verbatims depuis un fichier JSON MCP"""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    verbatims = []
    # Format MCP: [{"type": "text", "text": "{...json avec rows...}"}]
    for item in data:
        if item.get("type") == "text":
            inner_data = json.loads(item["text"])
            if "rows" in inner_data:
                for row in inner_data["rows"]:
                    if "value_text" in row and row["value_text"]:
                        text = row["value_text"].strip()
                        if len(text) >= 5:
                            verbatims.append(text)
    return verbatims


def preprocess(text):
    """Prétraitement minimal"""
    text = text.lower()
    text = re.sub(r'[^\w\sàâäéèêëïîôùûüç]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def compute_tfidf(verbatims, n_top=25):
    """Calcule TF-IDF et retourne les top termes"""

    # Prétraitement
    processed = [preprocess(v) for v in verbatims]

    # Paramètres adaptatifs
    n_docs = len(processed)
    min_df_adaptive = max(5, int(n_docs * 0.001))  # 0.1% minimum

    print(f"Corpus: {n_docs} documents")
    print(f"min_df adaptatif: {min_df_adaptive}")

    # TF-IDF avec n-grams 1-3
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=min_df_adaptive,
        max_df=0.5,
        max_features=1000,
        stop_words=list(STOPWORDS_FR),
        token_pattern=r'\b[a-zàâäéèêëïîôùûüç]{3,}\b'  # Mots de 3+ lettres
    )

    tfidf_matrix = vectorizer.fit_transform(processed)
    feature_names = vectorizer.get_feature_names_out()

    # Scores moyens par terme
    mean_scores = np.asarray(tfidf_matrix.mean(axis=0)).flatten()

    # Compter les occurrences (document frequency)
    doc_freq = np.asarray((tfidf_matrix > 0).sum(axis=0)).flatten()

    # Top termes par score TF-IDF moyen
    top_indices = mean_scores.argsort()[::-1][:n_top]

    results = []
    for idx in top_indices:
        term = feature_names[idx]
        score = mean_scores[idx]
        count = doc_freq[idx]
        results.append({
            'term': term,
            'tfidf_score': round(score, 4),
            'doc_count': int(count)
        })

    return results


def format_markdown(results, total_verbatims):
    """Formate les résultats en markdown"""

    # 10 premiers termes - ligne principale
    main_terms = results[:10]
    main_line = " --- ".join([f"**{r['term']}** ({r['doc_count']:,})" for r in main_terms])

    # 10 termes suivants
    secondary_terms = results[10:20]
    secondary_line = " --- ".join([f"**{r['term']}** ({r['doc_count']:,})" for r in secondary_terms])

    # 5 derniers
    extra_terms = results[20:25]
    extra_line = " --- ".join([f"**{r['term']}** ({r['doc_count']:,})" for r in extra_terms])

    md = f"""## Analyse TF-IDF - Conditions de travail (professionnels)

**Corpus analysé** : {total_verbatims:,} verbatims

### Termes les plus saillants (Top 10)

{main_line}

### Termes complémentaires (11-20)

{secondary_line}

### Termes additionnels (21-25)

{extra_line}

---
*Méthode : TF-IDF n-grams 1-3, min_df adaptatif ({max(5, int(total_verbatims * 0.001))}), max_df 0.5*
"""
    return md


def main():
    print("Chargement des verbatims...")
    all_verbatims = []

    for i, filepath in enumerate(FILES, 1):
        try:
            vbs = load_verbatims_from_file(filepath)
            print(f"  Fichier {i}: {len(vbs)} verbatims")
            all_verbatims.extend(vbs)
        except Exception as e:
            print(f"  Erreur fichier {i}: {e}")

    print(f"\nTotal: {len(all_verbatims)} verbatims chargés")

    print("\nCalcul TF-IDF...")
    results = compute_tfidf(all_verbatims, n_top=25)

    print("\n" + "="*60)
    print("RÉSULTATS TOP 25 TERMES")
    print("="*60)
    for i, r in enumerate(results, 1):
        print(f"{i:2}. {r['term']:30} | score={r['tfidf_score']:.4f} | docs={r['doc_count']:,}")

    # Markdown
    md_output = format_markdown(results, len(all_verbatims))
    print("\n" + "="*60)
    print("SORTIE MARKDOWN")
    print("="*60)
    print(md_output)

    return results, len(all_verbatims), md_output


if __name__ == "__main__":
    main()
