#!/usr/bin/env python3
"""
TF-IDF Analysis for Prevention theme
Reads verbatims from SQL extraction files and computes TF-IDF
"""

import json
import os
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# List of SQL result files
SQL_RESULT_FILES = [
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203518493.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203525511.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203529821.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203536452.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203547023.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203554898.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203562372.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203568619.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203571917.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203575138.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203580028.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203584389.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203587724.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203593438.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203597105.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203599751.txt",
]

# French stopwords (extended list)
FRENCH_STOPWORDS = {
    'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'au', 'aux', 'ce', 'cette', 'ces',
    'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'son', 'sa', 'ses', 'notre', 'nos', 'votre', 'vos',
    'leur', 'leurs', 'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles',
    'et', 'ou', 'mais', 'donc', 'or', 'ni', 'car', 'que', 'qui', 'quoi', 'dont', 'où',
    'si', 'ne', 'pas', 'plus', 'moins', 'très', 'trop', 'peu', 'bien', 'mal', 'mieux',
    'pour', 'par', 'avec', 'sans', 'sous', 'sur', 'dans', 'en', 'entre', 'vers', 'chez',
    'être', 'avoir', 'faire', 'dire', 'aller', 'voir', 'savoir', 'pouvoir', 'vouloir', 'devoir',
    'est', 'sont', 'était', 'été', 'soit', 'suis', 'es', 'êtes', 'sommes', 'serait', 'sera',
    'ai', 'as', 'avons', 'avez', 'ont', 'eu', 'aura', 'aurait',
    'fait', 'fais', 'faites', 'font', 'fera', 'ferait',
    'dit', 'dis', 'dites', 'disent',
    'va', 'vais', 'vas', 'allons', 'allez', 'vont', 'irait', 'ira',
    'peut', 'peux', 'peuvent', 'pouvez', 'pouvons', 'pu', 'pourrait', 'pourra',
    'veut', 'veux', 'veulent', 'voulez', 'voulons', 'voulu', 'voudrait',
    'doit', 'dois', 'doivent', 'devez', 'devons', 'devrait', 'devra',
    'sait', 'sais', 'savent', 'savez', 'savons', 'su', 'saurait',
    'voit', 'vois', 'voient', 'voyez', 'voyons', 'vu', 'verrait',
    'ça', 'cela', 'ceci', 'celui', 'celle', 'ceux', 'celles',
    'tout', 'toute', 'tous', 'toutes', 'autre', 'autres', 'même', 'mêmes',
    'quel', 'quelle', 'quels', 'quelles', 'quelque', 'quelques',
    'chaque', 'chacun', 'chacune', 'aucun', 'aucune', 'certain', 'certains', 'certaine', 'certaines',
    'comme', 'comment', 'quand', 'pourquoi', 'parce', 'lorsque', 'alors', 'ainsi', 'aussi', 'encore',
    'toujours', 'jamais', 'souvent', 'parfois', 'déjà', 'maintenant', 'après', 'avant', 'pendant',
    'depuis', 'jusqu', 'jusque', 'dès', 'lors', 'tandis', 'pendant',
    'beaucoup', 'peu', 'assez', 'tellement', 'autant', 'tant', 'combien',
    'oui', 'non', 'peut-être', 'vraiment', 'seulement',
    'il y a', 'y a', 'il faut', 'faut', 'falloir', 'fallu', 'faudrait',
    'avoir', 'etc', 'via', 'car', 'donc', 'cependant', 'néanmoins', 'toutefois',
    'notamment', 'particulièrement', 'également', 'surtout',
    # Additional common words to filter
    'an', 'ans', 'année', 'années', 'jour', 'jours', 'fois', 'temps', 'part', 'cas',
    'chose', 'choses', 'façon', 'manière', 'point', 'niveau', 'type', 'genre',
    'mettre', 'mis', 'mise', 'mettant', 'prendre', 'pris', 'prise', 'prenant',
    'aller', 'allé', 'allée', 'allant', 'venir', 'venu', 'venue', 'venant',
    'penser', 'pensé', 'pensant', 'croire', 'cru', 'croyant',
    'aujourd', 'hui', "aujourd'hui", 'demain', 'hier',
    'afin', 'contre', 'vu', 'été', 'étant', 'ayant',
    # Single letters and numbers
    'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
    '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '20', '30', '40', '50', '100',
    # Common but low-value words
    'exemple', 'ex', 'etc', 'voire', 'cf', 'nb', 'or', 'sinon',
    'bon', 'bons', 'bonne', 'bonnes', 'grand', 'grands', 'grande', 'grandes',
    'petit', 'petits', 'petite', 'petites', 'nouveau', 'nouveaux', 'nouvelle', 'nouvelles',
    'premier', 'premiers', 'première', 'premières', 'dernier', 'derniers', 'dernière', 'dernières',
    'seul', 'seuls', 'seule', 'seules', 'vrai', 'vrais', 'vraie', 'vraies',
    'propre', 'propres', 'possible', 'possibles', 'important', 'importants', 'importante', 'importantes',
    'général', 'généraux', 'générale', 'générales', 'principal', 'principaux', 'principale', 'principales',
    # Very common but not specific
    'personne', 'personnes', 'gens', 'monde', 'france', 'français', 'française', 'françaises', 'pays',
    'question', 'questions', 'réponse', 'réponses', 'problème', 'problèmes', 'solution', 'solutions',
    'exemple', 'exemples', 'raison', 'raisons', 'besoin', 'besoins',
    'place', 'places', 'côté', 'côtés', 'face', 'faces',
    'effet', 'effets', 'cause', 'causes', 'suite', 'suites',
    'long', 'longs', 'longue', 'longues', 'court', 'courts', 'courte', 'courtes',
    'haut', 'hauts', 'haute', 'hautes', 'bas', 'basse', 'basses',
    'actuel', 'actuels', 'actuelle', 'actuelles',
}


def load_verbatims_from_file(filepath):
    """Load verbatims from a SQL result JSON file"""
    verbatims = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse the JSON array
        data = json.loads(content)

        # The data is a list of messages, find the one with tool_result
        for item in data:
            if item.get('type') == 'text':
                text = item.get('text', '')
                # Parse the embedded JSON
                try:
                    result = json.loads(text)
                    if result.get('success') and 'data' in result:
                        rows = result['data'].get('rows', [])
                        for row in rows:
                            value_text = row.get('value_text', '')
                            if value_text and len(value_text.strip()) >= 5:
                                verbatims.append(value_text.strip())
                except json.JSONDecodeError:
                    pass
    except Exception as e:
        print(f"Error loading {filepath}: {e}")

    return verbatims


def preprocess_text(text):
    """Basic preprocessing: lowercase, remove special chars"""
    text = text.lower()
    # Keep only letters, numbers, spaces and accented chars
    text = re.sub(r'[^a-zàâäéèêëïîôùûüœæç\s\'-]', ' ', text)
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def compute_tfidf(verbatims, top_n=25):
    """Compute TF-IDF and return top terms with document frequencies"""

    # Preprocess all verbatims
    processed = [preprocess_text(v) for v in verbatims]

    # Calculate min_df: 0.05% for >100K verbatims, else 0.1%
    total = len(verbatims)
    if total > 100000:
        min_df_ratio = 0.0005  # 0.05%
    else:
        min_df_ratio = 0.001  # 0.1%

    min_df = max(5, int(total * min_df_ratio))  # At least 5 documents

    print(f"Total verbatims: {total}")
    print(f"min_df: {min_df} ({min_df_ratio*100:.2f}%)")

    # Initialize TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=min_df,
        max_df=0.5,
        max_features=500,
        stop_words=list(FRENCH_STOPWORDS),
        token_pattern=r"(?u)\b[a-zàâäéèêëïîôùûüœæç][a-zàâäéèêëïîôùûüœæç'-]+\b"
    )

    # Fit and transform
    tfidf_matrix = vectorizer.fit_transform(processed)
    feature_names = vectorizer.get_feature_names_out()

    # Get document frequencies (number of docs containing each term)
    doc_frequencies = np.asarray((tfidf_matrix > 0).sum(axis=0)).flatten()

    # Get average TF-IDF scores
    avg_tfidf = np.asarray(tfidf_matrix.mean(axis=0)).flatten()

    # Create results with both metrics
    results = []
    for idx, term in enumerate(feature_names):
        results.append({
            'term': term,
            'doc_freq': int(doc_frequencies[idx]),
            'avg_tfidf': float(avg_tfidf[idx])
        })

    # Sort by average TF-IDF (descending)
    results.sort(key=lambda x: x['avg_tfidf'], reverse=True)

    return results[:top_n], total


def format_markdown_output(tfidf_results, total_verbatims):
    """Format results as markdown"""

    # Top 10 main terms
    main_terms = tfidf_results[:10]
    main_line = " --- ".join([f"**{r['term']}** ({r['doc_freq']:,})" for r in main_terms])

    # Next 10 complementary terms
    comp_terms = tfidf_results[10:20]
    comp_line = ", ".join([f"{r['term']} ({r['doc_freq']:,})" for r in comp_terms])

    # Next 5 additional terms
    add_terms = tfidf_results[20:25]
    add_line = ", ".join([f"{r['term']} ({r['doc_freq']:,})" for r in add_terms])

    output = f"""## Analyse TF-IDF - Prevention (context_ids: 393, 394, 396, 437, 439)

**Total verbatims analysés : {total_verbatims:,}**

### Top 10 termes significatifs (avec fréquence documentaire)

{main_line}

### Termes complémentaires (rangs 11-20)

{comp_line}

### Termes additionnels (rangs 21-25)

{add_line}

---

### Détail complet (Top 25)

| Rang | Terme | Fréquence doc. | Score TF-IDF moyen |
|------|-------|----------------|-------------------|
"""

    for i, r in enumerate(tfidf_results, 1):
        output += f"| {i} | {r['term']} | {r['doc_freq']:,} | {r['avg_tfidf']:.6f} |\n"

    return output


def main():
    print("Loading verbatims from SQL result files...")

    all_verbatims = []
    for filepath in SQL_RESULT_FILES:
        if os.path.exists(filepath):
            verbatims = load_verbatims_from_file(filepath)
            print(f"  Loaded {len(verbatims)} verbatims from {os.path.basename(filepath)}")
            all_verbatims.extend(verbatims)
        else:
            print(f"  File not found: {filepath}")

    print(f"\nTotal verbatims loaded: {len(all_verbatims)}")

    if len(all_verbatims) == 0:
        print("No verbatims loaded. Exiting.")
        return

    print("\nComputing TF-IDF...")
    tfidf_results, total = compute_tfidf(all_verbatims, top_n=25)

    print("\nFormatting results...")
    markdown_output = format_markdown_output(tfidf_results, total)

    print("\n" + "="*80)
    print(markdown_output)
    print("="*80)

    # Save to file
    output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/prevention_tfidf_results.md"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown_output)
    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
