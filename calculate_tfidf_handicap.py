#!/usr/bin/env python3
"""
Calculate TF-IDF for Handicap theme verbatims.
Pure Python implementation - no sklearn required.
"""

import json
import re
import math
from collections import Counter, defaultdict

# Files containing extracted verbatims
FILES = [
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203504126.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203508782.txt"
]

# French stopwords
FRENCH_STOPWORDS = set([
    'le', 'la', 'les', 'de', 'des', 'du', 'un', 'une', 'et', 'en', 'a', 'au', 'aux',
    'ce', 'ces', 'cette', 'qui', 'que', 'quoi', 'dont', 'ou', 'pour', 'par', 'sur',
    'avec', 'sans', 'sous', 'dans', 'est', 'sont', 'etre', 'avoir', 'fait', 'faire',
    'il', 'elle', 'ils', 'elles', 'on', 'nous', 'vous', 'leur', 'leurs', 'se', 'son',
    'sa', 'ses', 'ne', 'pas', 'plus', 'moins', 'tres', 'tout', 'tous', 'toute', 'toutes',
    'mais', 'donc', 'car', 'si', 'ni', 'bien', 'aussi', 'comme', 'meme', 'encore',
    'alors', 'apres', 'avant', 'chez', 'entre', 'vers', 'depuis', 'quand', 'comment',
    'pourquoi', 'quel', 'quelle', 'quels', 'quelles', 'cela', 'ceci', 'ca', 'ete',
    'peu', 'trop', 'assez', 'beaucoup', 'autre', 'autres', 'chaque', 'plusieurs',
    'certains', 'certaines', 'quelques', 'aucun', 'aucune', 'mon', 'ma', 'mes', 'ton',
    'ta', 'tes', 'notre', 'nos', 'votre', 'vos', 'je', 'tu', 'lui', 'moi', 'toi',
    'y', 'ci', 'la', 'hui', 'peut', 'peuvent', 'doit', 'doivent', 'faut', 'eux',
    'falloir', 'pouvoir', 'vouloir', 'aller', 'venir', 'voir', 'dire', 'prendre',
    'mettre', 'donner', 'savoir', 'passer', 'parler', 'trouver', 'rester', 'devenir',
    'partir', 'tenir', 'porter', 'vivre', 'permettre', 'tant', 'tel', 'telle', 'ainsi',
    'etre', 'avoir', 'ete', 'ont', 'avons', 'avez', 'sont', 'sommes', 'etes', 'etait',
    'etaient', 'suis', 'es', 'serait', 'seraient', 'sera', 'seront', 'soit', 'soient',
    'd', 'l', 'n', 's', 'c', 'qu', 'm', 't', 'j', 'lorsque', 'puisque', 'parce',
    'cependant', 'neanmoins', 'toutefois', 'lors', 'car', 'or', 'donc', 'ni',
    'ya', 'celle', 'celui', 'ceux', 'celles', 'ces', 'dont', 'lequel', 'laquelle',
    'lesquels', 'lesquelles', 'duquel', 'desquels', 'auquel', 'auxquels'
])


def load_verbatims():
    """Load verbatims from MCP result files."""
    verbatims = []

    for filepath in FILES:
        print(f"Loading {filepath}...")
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse JSON array
        data = json.loads(content)

        # Extract text from the JSON structure
        if isinstance(data, list) and len(data) > 0:
            inner_json = json.loads(data[0]['text'])
            if inner_json.get('success') and 'data' in inner_json:
                rows = inner_json['data'].get('rows', [])
                for row in rows:
                    text = row.get('value_text', '')
                    if text and len(text.strip()) >= 5:
                        verbatims.append(text.strip())

    print(f"Total verbatims loaded: {len(verbatims)}")
    return verbatims


def normalize_text(text):
    """Normalize French text - remove accents for matching."""
    replacements = {
        'à': 'a', 'â': 'a', 'ä': 'a', 'á': 'a',
        'è': 'e', 'é': 'e', 'ê': 'e', 'ë': 'e',
        'ì': 'i', 'í': 'i', 'î': 'i', 'ï': 'i',
        'ò': 'o', 'ó': 'o', 'ô': 'o', 'ö': 'o',
        'ù': 'u', 'ú': 'u', 'û': 'u', 'ü': 'u',
        'ÿ': 'y', 'ý': 'y',
        'ç': 'c', 'ñ': 'n',
        'œ': 'oe', 'æ': 'ae'
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def tokenize(text):
    """Tokenize and clean text."""
    # Lowercase and normalize
    text = text.lower()
    text = normalize_text(text)
    # Remove special characters
    text = re.sub(r'[^\w\s]', ' ', text)
    # Remove numbers
    text = re.sub(r'\d+', ' ', text)
    # Split and filter
    tokens = text.split()
    # Filter stopwords and short tokens
    tokens = [t for t in tokens if t not in FRENCH_STOPWORDS and len(t) >= 2]
    return tokens


def get_ngrams(tokens, n):
    """Generate n-grams from tokens."""
    if n == 1:
        return tokens
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def calculate_tfidf(verbatims, top_n=25):
    """Calculate TF-IDF and return top terms."""
    n_docs = len(verbatims)

    # Adaptive min_df
    if n_docs < 1000:
        min_df = 2
    elif n_docs < 10000:
        min_df = 5
    else:
        min_df = max(5, int(n_docs * 0.0005))

    max_df_ratio = 0.5
    max_df = int(n_docs * max_df_ratio)

    print(f"Parameters: min_df={min_df}, max_df={max_df} ({max_df_ratio*100}% of {n_docs} docs)")

    # Document frequency counter
    doc_freq = Counter()
    # Term frequency per document
    doc_terms = []

    print("Tokenizing documents...")
    for i, text in enumerate(verbatims):
        if i % 5000 == 0:
            print(f"  Processing doc {i}/{n_docs}...")

        tokens = tokenize(text)

        # Generate 1-grams, 2-grams, 3-grams
        all_terms = []
        for n in [1, 2, 3]:
            all_terms.extend(get_ngrams(tokens, n))

        # Count term frequency in this document
        term_counts = Counter(all_terms)
        doc_terms.append(term_counts)

        # Update document frequency (unique terms per doc)
        for term in set(all_terms):
            doc_freq[term] += 1

    print(f"Total unique terms before filtering: {len(doc_freq)}")

    # Filter terms by document frequency
    valid_terms = {
        term for term, count in doc_freq.items()
        if min_df <= count <= max_df
    }

    print(f"Valid terms after filtering: {len(valid_terms)}")

    # Calculate IDF for valid terms
    idf = {}
    for term in valid_terms:
        idf[term] = math.log(n_docs / (doc_freq[term] + 1)) + 1  # smoothed IDF

    # Calculate TF-IDF scores
    print("Calculating TF-IDF scores...")
    term_tfidf_sum = defaultdict(float)

    for term_counts in doc_terms:
        # Calculate max term frequency for normalization
        if not term_counts:
            continue
        max_tf = max(term_counts.values())

        for term, count in term_counts.items():
            if term in valid_terms:
                # Normalized TF * IDF
                tf = 0.5 + 0.5 * (count / max_tf) if max_tf > 0 else 0
                term_tfidf_sum[term] += tf * idf[term]

    # Average TF-IDF per term
    term_data = []
    for term in valid_terms:
        mean_tfidf = term_tfidf_sum[term] / n_docs
        term_data.append({
            'term': term,
            'count': doc_freq[term],
            'mean_tfidf': mean_tfidf
        })

    # Sort by mean TF-IDF
    term_data.sort(key=lambda x: x['mean_tfidf'], reverse=True)

    return term_data[:top_n], n_docs


def format_markdown(top_terms, total_verbatims):
    """Format results as markdown."""
    # Split into top 10 and next 10
    top_10 = top_terms[:10]
    next_10 = top_terms[10:20]

    # Format main line
    main_line = " --- ".join([f"**{t['term']}** ({t['count']})" for t in top_10])

    # Format complementary terms
    if next_10:
        comp_line = ", ".join([f"{t['term']} ({t['count']})" for t in next_10])
    else:
        comp_line = ""

    # Build markdown
    md = f"""## TF-IDF Thematique Handicap

**Verbatims analyses**: {total_verbatims:,}

### Termes principaux (Top 10)

{main_line}

### Termes complementaires (11-20)

{comp_line}

### Detail complet (Top 25)

| Rang | Terme | Occurrences | Score TF-IDF |
|------|-------|-------------|--------------|
"""

    for i, t in enumerate(top_terms[:25], 1):
        md += f"| {i} | {t['term']} | {t['count']:,} | {t['mean_tfidf']:.4f} |\n"

    return md


def main():
    print("=" * 60)
    print("TF-IDF Analysis for Handicap Theme")
    print("=" * 60)

    # Load verbatims
    verbatims = load_verbatims()

    if not verbatims:
        print("ERROR: No verbatims loaded!")
        return

    # Calculate TF-IDF
    print("\nCalculating TF-IDF...")
    top_terms, total = calculate_tfidf(verbatims, top_n=25)

    # Format and print results
    print("\n" + "=" * 60)
    markdown = format_markdown(top_terms, total)
    print(markdown)

    # Save to file
    output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/handicap_tfidf.md"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown)
    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
