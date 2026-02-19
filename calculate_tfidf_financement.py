#!/usr/bin/env python3
"""
Script pour calculer TF-IDF sur les verbatims de la thematique Financement
Extrait les verbatims depuis les fichiers temporaires et calcule TF-IDF avec n-grams 1-3
"""

import json
import glob
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# Repertoire des fichiers extraits
TOOL_RESULTS_DIR = "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/"

# Fichiers specifiques de l'extraction Financement (18 chunks de 10K verbatims)
SPECIFIC_FILES = [
    "mcp-pg-mt-execute_sql-1771203454424.txt",  # Offset 0
    "mcp-pg-mt-execute_sql-1771203471730.txt",  # Offset 10000
    "mcp-pg-mt-execute_sql-1771203487408.txt",  # Offset 20000
    "mcp-pg-mt-execute_sql-1771203490199.txt",  # Offset 30000
    "mcp-pg-mt-execute_sql-1771203498057.txt",  # Offset 40000
    "mcp-pg-mt-execute_sql-1771203516821.txt",  # Offset 50000
    "mcp-pg-mt-execute_sql-1771203536082.txt",  # Offset 60000
    "mcp-pg-mt-execute_sql-1771203546509.txt",  # Offset 70000
    "mcp-pg-mt-execute_sql-1771203555733.txt",  # Offset 80000
    "mcp-pg-mt-execute_sql-1771203567322.txt",  # Offset 90000
    "mcp-pg-mt-execute_sql-1771203580836.txt",  # Offset 100000
    "mcp-pg-mt-execute_sql-1771203585595.txt",  # Offset 110000
    "mcp-pg-mt-execute_sql-1771203589681.txt",  # Offset 120000
    "mcp-pg-mt-execute_sql-1771203594284.txt",  # Offset 130000
    "mcp-pg-mt-execute_sql-1771203600654.txt",  # Offset 140000
    "mcp-pg-mt-execute_sql-1771203611474.txt",  # Offset 150000
    "mcp-pg-mt-execute_sql-1771203614136.txt",  # Offset 160000
    "mcp-pg-mt-execute_sql-1771203615375.txt",  # Offset 170000
]

# Stopwords francais etendus
FRENCH_STOPWORDS = {
    'le', 'la', 'les', 'un', 'une', 'des', 'de', 'du', 'et', 'est', 'en', 'que', 'qui',
    'dans', 'ce', 'il', 'elle', 'ne', 'pas', 'plus', 'par', 'sur', 'pour', 'avec', 'au',
    'aux', 'son', 'sa', 'ses', 'leur', 'leurs', 'cette', 'ces', 'tout', 'tous', 'toute',
    'toutes', 'ou', 'mais', 'donc', 'car', 'ni', 'si', 'nous', 'vous', 'ils', 'elles',
    'je', 'tu', 'on', 'se', 'me', 'te', 'lui', 'y', 'a', 'ont', 'sont', 'etre', 'avoir',
    'faire', 'fait', 'faut', 'peut', 'doit', 'comme', 'meme', 'aussi', 'tres', 'bien',
    'mal', 'peu', 'trop', 'encore', 'toujours', 'jamais', 'rien', 'sans', 'sous', 'entre',
    'vers', 'chez', 'apres', 'avant', 'depuis', 'pendant', 'contre', 'jusque', 'jusqua',
    'alors', 'ainsi', 'cela', 'celui', 'ceux', 'celles', 'dont', 'quoi', 'comment',
    'pourquoi', 'quand', 'quel', 'quelle', 'quels', 'quelles', 'quelque', 'quelques',
    'autre', 'autres', 'moi', 'toi', 'soi', 'notre', 'votre', 'mon', 'ton', 'ma', 'ta',
    'mes', 'tes', 'nos', 'vos', 'chaque', 'plusieurs', 'certain', 'certaine', 'certains',
    'certaines', 'aucun', 'aucune', 'nul', 'nulle', 'tel', 'telle', 'tels', 'telles',
    'devrait', 'devra', 'devront', 'doit', 'doivent', 'peuvent', 'pourrait', 'pourraient',
    'serait', 'seraient', 'soit', 'soient', 'etait', 'etaient', 'ete', 'ayant', 'etant',
    'etc', 'ex', 'cest', 'ca', 'nan', 'oui', 'non', 'ya', 'quon', 'quil', 'quelle',
    'tant', 'car', 'donc', 'parce', 'lorsque', 'puisque', 'afin', 'deja'
}


def load_verbatims_from_files():
    """Charge tous les verbatims depuis les fichiers de resultats MCP"""
    all_verbatims = []

    # Utiliser uniquement les fichiers specifiques de l'extraction financement
    all_files = [TOOL_RESULTS_DIR + f for f in SPECIFIC_FILES]

    print(f"Fichiers trouves: {len(all_files)}")

    for filepath in all_files:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            # Le fichier contient un JSON array avec la structure [{"type": "text", "text": "..."}]
            data = json.loads(content)

            if isinstance(data, list) and len(data) > 0:
                # Extraire le texte JSON
                text_content = data[0].get('text', '')

                # Parser le JSON imbrique
                try:
                    result = json.loads(text_content)
                    if result.get('success') and result.get('data', {}).get('rows'):
                        rows = result['data']['rows']
                        for row in rows:
                            if 'value_text' in row and row['value_text']:
                                text = row['value_text'].strip()
                                if len(text) >= 5:
                                    all_verbatims.append(text)
                except json.JSONDecodeError:
                    pass
        except Exception as e:
            print(f"Erreur lecture {filepath}: {e}")

    return all_verbatims


def calculate_tfidf(verbatims, n_top=25):
    """Calcule TF-IDF avec n-grams 1-3"""
    n_docs = len(verbatims)
    print(f"Nombre de verbatims: {n_docs}")

    # Calculer min_df adaptatif (0.05% pour >100K)
    if n_docs > 100000:
        min_df = int(n_docs * 0.0005)  # 0.05%
    elif n_docs > 50000:
        min_df = int(n_docs * 0.001)  # 0.1%
    else:
        min_df = int(n_docs * 0.002)  # 0.2%

    min_df = max(min_df, 5)  # Minimum 5 occurrences
    print(f"min_df adaptatif: {min_df}")

    # Vectorizer TF-IDF
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=min_df,
        max_df=0.5,
        max_features=500,
        stop_words=list(FRENCH_STOPWORDS),
        token_pattern=r'\b[a-zA-ZàâäéèêëïîôùûüçÀÂÄÉÈÊËÏÎÔÙÛÜÇ]{3,}\b'
    )

    # Fit et transform
    tfidf_matrix = vectorizer.fit_transform(verbatims)
    feature_names = vectorizer.get_feature_names_out()

    # Calculer les scores moyens TF-IDF
    mean_tfidf = np.asarray(tfidf_matrix.mean(axis=0)).ravel()

    # Calculer aussi le document frequency (nombre de docs contenant le terme)
    doc_freq = np.asarray((tfidf_matrix > 0).sum(axis=0)).ravel()

    # Creer le classement
    results = []
    for idx, (term, score, count) in enumerate(zip(feature_names, mean_tfidf, doc_freq)):
        results.append({
            'term': term,
            'tfidf_score': float(score),
            'doc_count': int(count)
        })

    # Trier par score TF-IDF
    results.sort(key=lambda x: x['tfidf_score'], reverse=True)

    return results[:n_top], n_docs


def format_markdown(results, total_verbatims):
    """Formate les resultats en markdown"""
    if len(results) < 20:
        top10 = results
        next10 = []
    else:
        top10 = results[:10]
        next10 = results[10:20]

    # Ligne principale: top 10
    main_line = " --- ".join([f"**{r['term']}** ({r['doc_count']:,})" for r in top10])

    # Termes complementaires: 10 suivants
    if next10:
        complement_line = ", ".join([f"{r['term']} ({r['doc_count']:,})" for r in next10])
    else:
        complement_line = ""

    markdown = f"""## Analyse TF-IDF - Thematique Financement

**Total verbatims analyses: {total_verbatims:,}**

### Top 10 termes (TF-IDF)
{main_line}

### Termes complementaires (rang 11-20)
{complement_line}

### Detail des 25 premiers termes

| Rang | Terme | Occurrences | Score TF-IDF |
|------|-------|-------------|--------------|
"""
    for i, r in enumerate(results[:25], 1):
        markdown += f"| {i} | {r['term']} | {r['doc_count']:,} | {r['tfidf_score']:.4f} |\n"

    return markdown


if __name__ == "__main__":
    print("Chargement des verbatims...")
    verbatims = load_verbatims_from_files()

    if not verbatims:
        print("ERREUR: Aucun verbatim charge!")
        exit(1)

    print(f"\nCalcul TF-IDF sur {len(verbatims):,} verbatims...")
    results, total = calculate_tfidf(verbatims, n_top=25)

    print("\n" + "="*60)
    markdown = format_markdown(results, total)
    print(markdown)

    # Sauvegarder le resultat
    output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/financement_tfidf_results.md"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown)
    print(f"\nResultats sauvegardes dans: {output_path}")
