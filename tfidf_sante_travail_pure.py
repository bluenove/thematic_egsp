#!/usr/bin/env python3
"""
TF-IDF calculation for Sante au Travail verbatims
Pure Python implementation (no sklearn dependency)
Context IDs: 393, 394, 404, 437
"""

import json
import os
import re
import math
from collections import Counter, defaultdict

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

# French stopwords (extended)
FRENCH_STOPWORDS = set([
    'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'au', 'aux', 'ce', 'cette', 'ces',
    'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son', 'sa', 'ses', 'notre', 'nos', 'votre',
    'vos', 'leur', 'leurs', 'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles',
    'me', 'te', 'se', 'lui', 'eux', 'qui', 'que', 'quoi', 'dont', 'ou', 'et', 'mais',
    'donc', 'or', 'ni', 'car', 'ne', 'pas', 'plus', 'moins', 'tres', 'bien', 'mal', 'peu',
    'si', 'dans', 'sur', 'sous', 'avec', 'sans', 'pour', 'par', 'en', 'entre', 'vers',
    'chez', 'contre', 'apres', 'avant', 'depuis', 'pendant', 'comme', 'aussi', 'ainsi',
    'alors', 'encore', 'toujours', 'jamais', 'deja', 'tout', 'tous', 'toute', 'toutes',
    'rien', 'personne', 'aucun', 'aucune', 'chaque', 'quelque', 'quelques', 'plusieurs',
    'meme', 'autre', 'autres', 'tel', 'telle', 'tels', 'telles', 'cela', 'ceci', 'ca',
    'etre', 'avoir', 'faire', 'pouvoir', 'devoir', 'vouloir', 'savoir', 'falloir', 'aller',
    'venir', 'voir', 'dire', 'prendre', 'mettre', 'donner', 'penser', 'croire', 'parler',
    'partir', 'rester', 'passer', 'trouver', 'arriver', 'sortir', 'entrer',
    'est', 'sont', 'etait', 'etaient', 'sera', 'seront', 'suis', 'es', 'sommes', 'etes',
    'ai', 'as', 'avons', 'avez', 'ont', 'avait', 'avaient', 'aura', 'auront', 'faut',
    'peut', 'peuvent', 'doit', 'doivent', 'veut', 'veulent', 'sait', 'savent', 'va', 'vont',
    'fait', 'font', 'dit', 'disent', 'non', 'oui', 'bon', 'bonne', 'quand', 'comment',
    'pourquoi', 'combien', 'quel', 'quelle', 'quels', 'quelles', 'faudrait',
    'ceux', 'celle', 'celles', 'celui', 'vraiment', 'souvent', 'parfois', 'beaucoup',
    'certain', 'certains', 'certaines', 'certaine', 'notamment', 'etc', 'afin', 'parce',
    'puisque', 'lorsque', 'tant', 'surtout', 'seul', 'seule', 'seuls', 'seules', 'ici',
    'ailleurs', 'hui', 'aujourd', "aujourd'hui", 'trop', 'assez', 'plutot', 'voire',
    'soit', 'sinon', 'moi', 'toi', 'soi', 'lequel', 'laquelle', 'lesquels', 'lesquelles',
    'auquel', 'auxquels', 'auxquelles', 'duquel', 'desquels', 'desquelles', 'ci', 'voici',
    'voila', 'ete', 'etant', 'ayant', 'eu', 'eut', 'eux', 'cet', 'y', 'qu', 'd', 'l', 'c',
    'j', 's', 'n', 'm', 't', 'a', 'travail', 'sante', 'sante travail'  # Domain-specific too common
])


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


def extract_ngrams(text, n=1):
    """Extract n-grams from text"""
    words = text.split()
    if n == 1:
        return [w for w in words if len(w) > 2 and w not in FRENCH_STOPWORDS]
    else:
        ngrams = []
        for i in range(len(words) - n + 1):
            ngram = ' '.join(words[i:i+n])
            # Check if any word is a stopword
            ngram_words = ngram.split()
            if not any(w in FRENCH_STOPWORDS for w in ngram_words) and all(len(w) > 2 for w in ngram_words):
                ngrams.append(ngram)
        return ngrams


def calculate_tfidf(verbatims, n_terms=25, min_df=50, max_df_ratio=0.5):
    """Calculate TF-IDF and return top terms with counts"""

    n_docs = len(verbatims)
    max_df = int(n_docs * max_df_ratio)

    print(f"Processing {n_docs} documents...")
    print(f"min_df={min_df}, max_df={max_df}")

    # Extract all n-grams and count document frequencies
    doc_freq = Counter()  # Number of documents containing each term
    term_freq = Counter()  # Total occurrences across all documents

    for i, verbatim in enumerate(verbatims):
        if i % 10000 == 0:
            print(f"  Processing document {i}/{n_docs}...")

        text = preprocess_text(verbatim)
        doc_terms = set()

        # Extract 1-grams, 2-grams, and 3-grams
        for n in range(1, 4):
            ngrams = extract_ngrams(text, n)
            for ng in ngrams:
                term_freq[ng] += 1
                doc_terms.add(ng)

        # Count document frequency
        for term in doc_terms:
            doc_freq[term] += 1

    print(f"Total unique terms before filtering: {len(doc_freq)}")

    # Filter by document frequency
    valid_terms = {term: df for term, df in doc_freq.items()
                   if min_df <= df <= max_df}

    print(f"Terms after df filtering: {len(valid_terms)}")

    # Calculate IDF for valid terms
    idf = {}
    for term, df in valid_terms.items():
        idf[term] = math.log(n_docs / df) + 1  # Smoothed IDF

    # Calculate TF-IDF scores (using term frequency * IDF)
    tfidf_scores = {}
    for term in valid_terms:
        tf = term_freq[term] / n_docs  # Normalized term frequency
        tfidf_scores[term] = tf * idf[term]

    # Sort by TF-IDF score
    sorted_terms = sorted(tfidf_scores.items(), key=lambda x: x[1], reverse=True)

    # Get top terms
    results = []
    for term, score in sorted_terms[:n_terms]:
        results.append({
            'term': term,
            'score': score,
            'count': doc_freq[term]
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
        print("\nCalculating TF-IDF...")
        results = calculate_tfidf(verbatims, n_terms=25, min_df=50)

        print("\nGenerating markdown...")
        markdown = format_markdown(results, len(verbatims))
        print("\n" + "="*60)
        print(markdown)

        # Save to file
        output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/sante_travail_tfidf.md"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)
        print(f"\nResults saved to: {output_path}")
    else:
        print("No verbatims loaded!")
