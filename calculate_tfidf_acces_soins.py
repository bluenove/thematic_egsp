#!/usr/bin/env python3
"""
Script pour calculer le TF-IDF sur les verbatims acces_soins extraits via MCP.
Les fichiers JSON sont dans le dossier tool-results avec timestamps 1771203*.
"""

import json
import os
import re
from collections import Counter
from pathlib import Path

# Paramètres TF-IDF
NGRAM_RANGE = (1, 3)
MAX_DF = 0.5
TOP_N = 25

# Répertoire des fichiers extraits
TOOL_RESULTS_DIR = Path("/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results")

# Timestamps des fichiers de cette extraction (acces_soins)
# Les fichiers ont été créés avec timestamps commençant par 1771203
TARGET_TIMESTAMPS = [
    "1771203499425",
    "1771203518742",
    "1771203526549",
    "1771203532962",
    "1771203549726",
    "1771203568473",
    "1771203572303",
    "1771203574872",
    "1771203579014",
    "1771203582667",
    "1771203596323",
    "1771203599131",
    "1771203601782",
    "1771203603907",
    "1771203605831",
    "1771203615259",
    "1771203616914",
    "1771203617610",
]

def load_verbatims():
    """Charge tous les verbatims depuis les fichiers JSON extraits."""
    verbatims = []

    for ts in TARGET_TIMESTAMPS:
        filepath = TOOL_RESULTS_DIR / f"mcp-pg-mt-execute_sql-{ts}.txt"
        if filepath.exists():
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Format: [{"type": "text", "text": "{\"success\": true, \"data\": {\"rows\": [{\"value_text\": \"...\"}]}}"}]
                    if isinstance(data, list) and len(data) > 0:
                        inner_data = json.loads(data[0].get('text', '{}'))
                        if inner_data.get('success'):
                            rows = inner_data.get('data', {}).get('rows', [])
                            for row in rows:
                                text = row.get('value_text', '')
                                if text and len(text.strip()) >= 5:
                                    verbatims.append(text.strip())
                print(f"  Fichier {ts}: {len(verbatims)} verbatims cumulés")
            except Exception as e:
                print(f"  Erreur fichier {ts}: {e}")

    return verbatims

def preprocess_text(text):
    """Prétraitement du texte pour TF-IDF."""
    # Minuscules
    text = text.lower()
    # Supprimer ponctuation (garder espaces et lettres accentuées)
    text = re.sub(r'[^\w\s\u00e0-\u00ff]', ' ', text)
    # Supprimer chiffres
    text = re.sub(r'\d+', '', text)
    # Normaliser espaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def get_ngrams(text, n):
    """Extrait les n-grams d'un texte."""
    words = text.split()
    if len(words) < n:
        return []
    return [' '.join(words[i:i+n]) for i in range(len(words) - n + 1)]

def calculate_tfidf(verbatims, ngram_range=(1, 3), max_df=0.5, top_n=25):
    """
    Calcule TF-IDF avec n-grams.

    Args:
        verbatims: Liste de textes
        ngram_range: Tuple (min_n, max_n) pour n-grams
        max_df: Fréquence documentaire maximale (filtre termes trop fréquents)
        top_n: Nombre de termes à retourner

    Returns:
        Liste de tuples (terme, score, count)
    """
    import math

    n_docs = len(verbatims)
    print(f"\nCalcul TF-IDF sur {n_docs} documents...")

    # min_df adaptatif: 0.05% pour >100K verbatims
    min_df_ratio = 0.0005 if n_docs > 100000 else 0.001
    min_df = max(5, int(n_docs * min_df_ratio))
    print(f"  min_df adaptatif: {min_df} ({min_df_ratio*100:.2f}%)")
    print(f"  max_df: {max_df*100:.0f}%")

    # Stopwords français basiques
    stopwords = {
        'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'à', 'au', 'aux',
        'pour', 'par', 'sur', 'avec', 'dans', 'ce', 'cette', 'ces', 'que', 'qui', 'quoi',
        'il', 'elle', 'ils', 'elles', 'on', 'nous', 'vous', 'je', 'tu', 'se', 'son', 'sa',
        'ses', 'leur', 'leurs', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'notre', 'votre',
        'ne', 'pas', 'plus', 'moins', 'très', 'trop', 'bien', 'mal', 'tout', 'tous', 'toute',
        'toutes', 'autre', 'autres', 'même', 'mêmes', 'être', 'avoir', 'faire', 'dit', 'dire',
        'fait', 'peut', 'doit', 'faut', 'sont', 'est', 'a', 'ont', 'était', 'été', 'ai', 'as',
        'y', 'ou', 'où', 'si', 'mais', 'donc', 'car', 'ni', 'comme', 'aussi', 'quand', 'dont',
        'c', 'd', 'l', 'm', 'n', 's', 't', 'qu', 'j', 'jusqu', 'lorsque', 'sans', 'ça', 'cela',
        'celui', 'celle', 'ceux', 'celles', 'quel', 'quelle', 'quels', 'quelles', 'encore',
        'déjà', 'toujours', 'jamais', 'souvent', 'parfois', 'peu', 'beaucoup', 'assez', 'ici',
        'là', 'alors', 'ainsi', 'avant', 'après', 'pendant', 'depuis', 'entre', 'vers', 'chez',
        'sous', 'contre', 'selon', 'etc', 'via', 'nbsp', 'chose', 'choses', 'fois', 'ans', 'an',
        'jour', 'jours', 'mois', 'année', 'années', 'temps', 'moment', 'cas', 'part', 'côté',
        'point', 'points', 'niveau', 'façon', 'manière', 'raison', 'exemple', 'effet', 'suite'
    }

    # Calcul DF (Document Frequency) pour tous les n-grams
    print("  Calcul des fréquences documentaires...")
    df_counter = Counter()
    tf_docs = []  # TF par document

    for i, verbatim in enumerate(verbatims):
        if i % 50000 == 0:
            print(f"    {i}/{n_docs} documents traités...")

        text = preprocess_text(verbatim)
        doc_terms = Counter()

        # Extraire n-grams
        for n in range(ngram_range[0], ngram_range[1] + 1):
            ngrams = get_ngrams(text, n)
            for ngram in ngrams:
                # Filtrer stopwords (pour unigrams)
                if n == 1 and ngram in stopwords:
                    continue
                # Filtrer n-grams commençant/finissant par stopword
                words = ngram.split()
                if words[0] in stopwords or words[-1] in stopwords:
                    continue
                # Filtrer termes trop courts
                if len(ngram.replace(' ', '')) < 3:
                    continue
                doc_terms[ngram] += 1

        # Compter DF (chaque terme 1 fois par doc)
        for term in doc_terms:
            df_counter[term] += 1

        tf_docs.append(doc_terms)

    print(f"  {len(df_counter)} termes uniques trouvés")

    # Filtrer par min_df et max_df
    max_df_count = int(n_docs * max_df)
    valid_terms = {
        term for term, df in df_counter.items()
        if df >= min_df and df <= max_df_count
    }
    print(f"  {len(valid_terms)} termes après filtrage min_df/max_df")

    # Calculer IDF
    idf = {}
    for term in valid_terms:
        idf[term] = math.log(n_docs / df_counter[term]) + 1  # smooth IDF

    # Calculer TF-IDF total (somme sur tous les docs)
    print("  Calcul TF-IDF...")
    tfidf_total = Counter()
    term_count = Counter()  # Comptage brut des occurrences

    for doc_terms in tf_docs:
        for term, tf in doc_terms.items():
            if term in valid_terms:
                tfidf_total[term] += tf * idf[term]
                term_count[term] += tf

    # Top N termes
    top_terms = tfidf_total.most_common(top_n)

    results = []
    for term, score in top_terms:
        results.append({
            'term': term,
            'tfidf_score': round(score, 2),
            'count': term_count[term],
            'df': df_counter[term],
            'df_pct': round(df_counter[term] / n_docs * 100, 2)
        })

    return results

def format_markdown(results, total_verbatims):
    """Formate les résultats en markdown."""
    # Ligne principale: 10 premiers
    main_terms = results[:10]
    main_line = " --- ".join([f"**{r['term']}** ({r['count']:,})" for r in main_terms])

    # Termes complémentaires: 10 suivants
    extra_terms = results[10:20]
    if extra_terms:
        extra_line = ", ".join([f"{r['term']} ({r['count']:,})" for r in extra_terms])
    else:
        extra_line = ""

    # Termes additionnels: 5 derniers
    additional = results[20:25]
    if additional:
        additional_line = ", ".join([f"{r['term']} ({r['count']:,})" for r in additional])
    else:
        additional_line = ""

    markdown = f"""## Analyse TF-IDF - Thématique "Accès aux soins"

**Total verbatims analysés : {total_verbatims:,}**

### Termes les plus discriminants (Top 10)

{main_line}

### Termes complémentaires (11-20)

{extra_line}

### Termes additionnels (21-25)

{additional_line}

### Tableau détaillé (Top 25)

| Rang | Terme | Occurrences | Score TF-IDF | DF (docs) | DF (%) |
|------|-------|-------------|--------------|-----------|--------|
"""

    for i, r in enumerate(results, 1):
        markdown += f"| {i} | {r['term']} | {r['count']:,} | {r['tfidf_score']:,.0f} | {r['df']:,} | {r['df_pct']:.2f}% |\n"

    return markdown

def main():
    print("=" * 60)
    print("Extraction et calcul TF-IDF - Accès aux soins")
    print("=" * 60)

    # Charger les verbatims
    print("\n1. Chargement des verbatims...")
    verbatims = load_verbatims()
    print(f"\n   Total: {len(verbatims):,} verbatims chargés")

    if len(verbatims) == 0:
        print("ERREUR: Aucun verbatim chargé!")
        return

    # Calculer TF-IDF
    print("\n2. Calcul TF-IDF...")
    results = calculate_tfidf(
        verbatims,
        ngram_range=NGRAM_RANGE,
        max_df=MAX_DF,
        top_n=TOP_N
    )

    # Formater en markdown
    print("\n3. Formatage des résultats...")
    markdown = format_markdown(results, len(verbatims))

    print("\n" + "=" * 60)
    print("RÉSULTATS")
    print("=" * 60)
    print(markdown)

    # Sauvegarder
    output_path = Path("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/acces_soins_tfidf_results.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown)
    print(f"\nRésultats sauvegardés dans: {output_path}")

    return verbatims, results

if __name__ == "__main__":
    main()
