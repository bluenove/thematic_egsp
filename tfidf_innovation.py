#!/usr/bin/env python3
"""
TF-IDF calculation for Innovation theme (context_ids: 396, 439)
"""

import json
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# French stopwords
FRENCH_STOPWORDS = set([
    'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'à', 'au', 'aux',
    'ce', 'cette', 'ces', 'que', 'qui', 'quoi', 'quel', 'quelle', 'quels', 'quelles',
    'pour', 'par', 'sur', 'dans', 'avec', 'sans', 'sous', 'entre', 'vers', 'chez',
    'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles', 'je', 'tu', 'me', 'te', 'se',
    'son', 'sa', 'ses', 'leur', 'leurs', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes',
    'notre', 'nos', 'votre', 'vos', 'lui', 'eux', 'y', 'ne', 'pas', 'plus', 'moins',
    'être', 'est', 'sont', 'était', 'été', 'avoir', 'a', 'ont', 'avait', 'eu',
    'faire', 'fait', 'faut', 'peut', 'peuvent', 'doit', 'doivent', 'tout', 'tous',
    'toute', 'toutes', 'autre', 'autres', 'même', 'mêmes', 'aussi', 'ainsi', 'donc',
    'or', 'mais', 'où', 'car', 'si', 'ni', 'soit', 'très', 'bien', 'peu', 'trop',
    'beaucoup', 'assez', 'encore', 'toujours', 'jamais', 'rien', 'personne', 'chaque',
    'quelque', 'quelques', 'plusieurs', 'certain', 'certains', 'certaine', 'certaines',
    'aucun', 'aucune', 'tel', 'tels', 'telle', 'telles', 'comme', 'quand', 'comment',
    'pourquoi', 'dont', 'lequel', 'laquelle', 'lesquels', 'lesquelles', 'celui', 'celle',
    'ceux', 'celles', 'ci', 'là', 'ici', 'ceci', 'cela', 'alors', 'puis', 'ensuite',
    'après', 'avant', 'pendant', 'depuis', 'jusqu', 'jusque', 'dès', 'fois', 'an', 'ans',
    'jour', 'jours', 'fois', 'cas', 'part', 'côté', 'effet', 'cours', 'fin', 'lieu',
    'moment', 'temps', 'point', 'manière', 'façon', 'sorte', 'type', 'genre', 'forme',
    'mise', 'mises', 'permettre', 'permet', 'permettant', 'etc', 'via', 'afin',
    'notamment', 'exemple', 'concernant', 'rapport', 'sein', 'niveau', 'terme',
    'termes', 'vue', 'face', 'suite', 'grâce', 'travers', 'fois', 'an', 'année',
    # Additional common words to filter
    'faire', 'fais', 'faisons', 'faites', 'font', 'faisait', 'faisaient',
    'mettre', 'met', 'mets', 'mettent', 'mise', 'mises',
    'avoir', 'ai', 'as', 'avons', 'avez', 'aura', 'aurait', 'auraient',
    'être', 'suis', 'es', 'sommes', 'êtes', 'serait', 'seraient',
    'aller', 'vais', 'vas', 'va', 'allons', 'allez', 'vont',
    'voir', 'vois', 'voit', 'voyons', 'voyez', 'voient',
    'dire', 'dis', 'dit', 'disons', 'disent',
    'prendre', 'prend', 'prends', 'prennent', 'pris', 'prise', 'prises',
    'donner', 'donne', 'donnent', 'donné', 'donnée', 'données',
    # More stopwords
    'ou', 'qu', 'non', 'oui', 'contre', 'c', 'd', 'l', 'n', 's', 'j', 'm', 't',
    'mieux', 'déjà', 'devrait', 'faudrait', 'vraiment', 'simplement',
])

def load_verbatims_from_json_files():
    """Load verbatims from saved JSON files."""
    base_path = Path("/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results")

    files = [
        "mcp-pg-mt-execute_sql-1771203488544.txt",
        "mcp-pg-mt-execute_sql-1771203503198.txt",
        "mcp-pg-mt-execute_sql-1771203519687.txt",
        "mcp-pg-mt-execute_sql-1771203538410.txt",
        "mcp-pg-mt-execute_sql-1771203554488.txt",
        "mcp-pg-mt-execute_sql-1771203564613.txt",
        "mcp-pg-mt-execute_sql-1771203566120.txt",
    ]

    all_verbatims = []

    for filename in files:
        filepath = base_path / filename
        print(f"Loading {filename}...")

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse the JSON array
        data = json.loads(content)

        # The structure is: [{"type": "text", "text": "{\"success\": true, \"data\": {\"rows\": [...], ...}}"}]
        if isinstance(data, list) and len(data) > 0:
            inner_text = data[0].get("text", "{}")
            inner_data = json.loads(inner_text)
            # Navigate to data.rows
            data_obj = inner_data.get("data", {})
            rows = data_obj.get("rows", [])

            for row in rows:
                text = row.get("value_text", "")
                if text and len(text.strip()) >= 5:
                    all_verbatims.append(text)

        print(f"  -> {len(all_verbatims)} verbatims total so far")

    return all_verbatims


def clean_text(text):
    """Clean and normalize text."""
    text = text.lower()
    text = re.sub(r'[^\w\s\-]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def calculate_tfidf(verbatims, n_top=25):
    """Calculate TF-IDF with n-grams 1-3."""
    print(f"\nCalculating TF-IDF on {len(verbatims)} verbatims...")

    # Clean texts
    cleaned = [clean_text(v) for v in verbatims]

    # Adaptive min_df based on corpus size
    n_docs = len(cleaned)
    if n_docs > 50000:
        min_df = 50
    elif n_docs > 10000:
        min_df = 20
    elif n_docs > 1000:
        min_df = 10
    else:
        min_df = 5

    print(f"Using min_df={min_df}, max_df=0.5, ngram_range=(1,3)")

    # TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=min_df,
        max_df=0.5,
        stop_words=list(FRENCH_STOPWORDS),
        max_features=5000,
    )

    tfidf_matrix = vectorizer.fit_transform(cleaned)
    feature_names = vectorizer.get_feature_names_out()

    print(f"Vocabulary size: {len(feature_names)} terms")

    # Calculate term frequencies (document frequency * mean TF-IDF score)
    # We use sum of TF-IDF scores as a proxy for importance
    tfidf_scores = np.asarray(tfidf_matrix.sum(axis=0)).flatten()

    # Document frequency (number of documents containing each term)
    doc_freq = np.asarray((tfidf_matrix > 0).sum(axis=0)).flatten()

    # Combine into results
    results = []
    for i, term in enumerate(feature_names):
        results.append({
            'term': term,
            'tfidf_sum': float(tfidf_scores[i]),
            'doc_freq': int(doc_freq[i]),
        })

    # Sort by TF-IDF sum (descending)
    results.sort(key=lambda x: x['tfidf_sum'], reverse=True)

    return results[:n_top]


def format_markdown(tfidf_results, n_verbatims):
    """Format results as markdown."""
    lines = []
    lines.append(f"## TF-IDF - Innovation ({n_verbatims:,} verbatims analysés)\n")

    # Top 10 in main line
    top_10 = tfidf_results[:10]
    main_line = " --- ".join([f"**{r['term']}** ({r['doc_freq']:,})" for r in top_10])
    lines.append(main_line)
    lines.append("")

    # Next 10 as complementary
    next_15 = tfidf_results[10:25]
    if next_15:
        lines.append("**Termes complémentaires:**")
        comp_line = ", ".join([f"{r['term']} ({r['doc_freq']:,})" for r in next_15])
        lines.append(comp_line)

    return "\n".join(lines)


def main():
    # Load verbatims
    verbatims = load_verbatims_from_json_files()
    print(f"\nTotal verbatims loaded: {len(verbatims):,}")

    # Calculate TF-IDF
    tfidf_results = calculate_tfidf(verbatims, n_top=25)

    # Format output
    markdown = format_markdown(tfidf_results, len(verbatims))

    print("\n" + "="*80)
    print(markdown)
    print("="*80)

    # Also save detailed results
    print("\n\nDetailed results (top 25):")
    for i, r in enumerate(tfidf_results, 1):
        print(f"{i:2}. {r['term']:40} | doc_freq: {r['doc_freq']:,} | tfidf_sum: {r['tfidf_sum']:.2f}")

    return markdown, len(verbatims)


if __name__ == "__main__":
    main()
