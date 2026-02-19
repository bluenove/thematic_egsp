#!/usr/bin/env python3
"""
TF-IDF calculation for Sante au Travail verbatims
Context IDs: 393, 394, 404, 437
"""

import json
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# Fichiers extraits pour sante_travail (timestamps 1771203...)
TOOL_RESULTS_DIR = "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results"

# Les fichiers correspondant a notre extraction (identifes par leur timestamp)
FILES = [
    "mcp-pg-mt-execute_sql-1771203452107.txt",
    "mcp-pg-mt-execute_sql-1771203455104.txt",
    "mcp-pg-mt-execute_sql-1771203460237.txt",
    "mcp-pg-mt-execute_sql-1771203465740.txt",
    "mcp-pg-mt-execute_sql-1771203473752.txt",
    "mcp-pg-mt-execute_sql-1771203481563.txt",
    "mcp-pg-mt-execute_sql-1771203492809.txt",
    "mcp-pg-mt-execute_sql-1771203499964.txt",
    "mcp-pg-mt-execute_sql-1771203509267.txt",
    "mcp-pg-mt-execute_sql-1771203516818.txt",
    "mcp-pg-mt-execute_sql-1771203530602.txt",
    "mcp-pg-mt-execute_sql-1771203536330.txt",
]

# French stopwords
FRENCH_STOPWORDS = [
    'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'au', 'aux', 'ce', 'cette', 'ces',
    'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son', 'sa', 'ses', 'notre', 'nos', 'votre',
    'vos', 'leur', 'leurs', 'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles',
    'me', 'te', 'se', 'lui', 'eux', 'qui', 'que', 'quoi', 'dont', 'ou', 'et', 'ou', 'mais',
    'donc', 'or', 'ni', 'car', 'ne', 'pas', 'plus', 'moins', 'tres', 'bien', 'mal', 'peu',
    'si', 'dans', 'sur', 'sous', 'avec', 'sans', 'pour', 'par', 'en', 'entre', 'vers',
    'chez', 'contre', 'apres', 'avant', 'depuis', 'pendant', 'comme', 'aussi', 'ainsi',
    'alors', 'encore', 'toujours', 'jamais', 'deja', 'tout', 'tous', 'toute', 'toutes',
    'rien', 'personne', 'aucun', 'aucune', 'chaque', 'quelque', 'quelques', 'plusieurs',
    'meme', 'autre', 'autres', 'tel', 'telle', 'tels', 'telles', 'cela', 'ceci', 'ca',
    'etre', 'avoir', 'faire', 'pouvoir', 'devoir', 'vouloir', 'savoir', 'falloir', 'aller',
    'venir', 'voir', 'dire', 'prendre', 'mettre', 'donner', 'penser', 'croire', 'parler',
    'partir', 'rester', 'passer', 'trouver', 'arriver', 'partir', 'sortir', 'entrer',
    'est', 'sont', 'etait', 'etaient', 'sera', 'seront', 'suis', 'es', 'sommes', 'etes',
    'ai', 'as', 'avons', 'avez', 'ont', 'avait', 'avaient', 'aura', 'auront', 'faut',
    'peut', 'peuvent', 'doit', 'doivent', 'veut', 'veulent', 'sait', 'savent', 'va', 'vont',
    'fait', 'font', 'dit', 'disent', 'non', 'oui', 'bon', 'bonne', 'quand', 'comment',
    'pourquoi', 'combien', 'quel', 'quelle', 'quels', 'quelles', 'il', 'faudrait', 'avoir',
    'etre', 'plus', 'que', 'les', 'des', 'une', 'aux', 'ceux', 'celle', 'celles', 'celui',
    'vraiment', 'souvent', 'parfois', 'beaucoup', 'certain', 'certains', 'certaines',
    'certaine', 'notamment', 'etc', 'car', 'donc', 'afin', 'parce', 'puisque', 'lorsque',
    'tant', 'surtout', 'seul', 'seule', 'seuls', 'seules', 'ici', 'ailleurs', 'hui',
    'aujourd', "aujourd'hui", 'tres', 'trop', 'assez', 'plutot', 'voire', 'soit', 'sinon',
    'moi', 'toi', 'soi', 'eux', 'elle', 'nous', 'vous', 'leur', 'leur', 'leurs', 'lequel',
    'laquelle', 'lesquels', 'lesquelles', 'auquel', 'auxquels', 'auxquelles', 'duquel',
    'desquels', 'desquelles', 'dont', 'ou', 'y', 'ci', 'la', 'voici', 'voila'
]

def load_verbatims():
    """Load all verbatims from extracted files"""
    verbatims = []

    for filename in FILES:
        filepath = os.path.join(TOOL_RESULTS_DIR, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Parse JSON array
                    data = json.loads(content)
                    # Extract text from response
                    if isinstance(data, list) and len(data) > 0:
                        text_content = data[0].get('text', '')
                        # Parse the nested JSON
                        try:
                            result = json.loads(text_content)
                            if result.get('success') and 'data' in result:
                                rows = result['data'].get('rows', [])
                                for row in rows:
                                    vt = row.get('value_text', '')
                                    if vt and len(vt.strip()) >= 5:
                                        verbatims.append(vt.strip())
                        except json.JSONDecodeError:
                            pass
            except Exception as e:
                print(f"Error loading {filename}: {e}")
        else:
            print(f"File not found: {filename}")

    return verbatims


def preprocess_text(text):
    """Basic text preprocessing"""
    # Lowercase
    text = text.lower()
    # Remove punctuation but keep spaces
    text = re.sub(r'[^\w\s]', ' ', text)
    # Remove numbers
    text = re.sub(r'\d+', '', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def calculate_tfidf(verbatims, n_terms=25):
    """Calculate TF-IDF and return top terms with counts"""

    # Preprocess
    processed = [preprocess_text(v) for v in verbatims]

    # Calculate adaptive min_df based on corpus size
    n_docs = len(processed)
    if n_docs > 50000:
        min_df = 50
    elif n_docs > 10000:
        min_df = 20
    else:
        min_df = 5

    print(f"Using min_df={min_df} for {n_docs} documents")

    # TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=min_df,
        max_df=0.5,
        max_features=1000,
        stop_words=FRENCH_STOPWORDS
    )

    # Fit and transform
    tfidf_matrix = vectorizer.fit_transform(processed)
    feature_names = vectorizer.get_feature_names_out()

    # Calculate mean TF-IDF scores across all documents
    mean_tfidf = np.asarray(tfidf_matrix.mean(axis=0)).flatten()

    # Get document frequencies (number of docs containing each term)
    doc_freq = np.asarray((tfidf_matrix > 0).sum(axis=0)).flatten()

    # Sort by mean TF-IDF score
    sorted_indices = mean_tfidf.argsort()[::-1]

    # Get top terms
    results = []
    for idx in sorted_indices[:n_terms]:
        term = feature_names[idx]
        score = mean_tfidf[idx]
        count = doc_freq[idx]
        results.append({
            'term': term,
            'score': float(score),
            'count': int(count)
        })

    return results


def format_markdown(results, total_verbatims):
    """Format results as markdown"""

    # Top 10 terms (main line)
    top10 = results[:10]
    main_line = " --- ".join([f"**{r['term']}** ({r['count']:,})" for r in top10])

    # Next 15 terms (complementary)
    next15 = results[10:25]
    complementary = ", ".join([f"{r['term']} ({r['count']:,})" for r in next15])

    markdown = f"""## Analyse TF-IDF - Sante au Travail

**Nombre total de verbatims analyses : {total_verbatims:,}**

### Top 10 termes TF-IDF (n-grams 1-3)

{main_line}

### Termes complementaires (rang 11-25)

{complementary}

### Details complets

| Rang | Terme | Occurrences | Score TF-IDF |
|------|-------|-------------|--------------|
"""

    for i, r in enumerate(results, 1):
        markdown += f"| {i} | {r['term']} | {r['count']:,} | {r['score']:.6f} |\n"

    return markdown


if __name__ == "__main__":
    print("Loading verbatims...")
    verbatims = load_verbatims()
    print(f"Loaded {len(verbatims)} verbatims")

    if len(verbatims) > 0:
        print("Calculating TF-IDF...")
        results = calculate_tfidf(verbatims, n_terms=25)

        print("\nGenerating markdown...")
        markdown = format_markdown(results, len(verbatims))
        print(markdown)

        # Save to file
        output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/sante_travail_tfidf.md"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)
        print(f"\nResults saved to: {output_path}")
    else:
        print("No verbatims loaded!")
