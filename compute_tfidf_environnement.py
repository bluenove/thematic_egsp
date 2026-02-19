#!/usr/bin/env python3
"""
Calcul TF-IDF pour la thématique Environnement
Extraction depuis les fichiers JSON temporaires MCP
"""

import json
import os
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import re

# Fichiers temporaires MCP contenant les verbatims
TEMP_FILES = [
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203477818.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203484064.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203486468.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203490902.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203495175.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203514011.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203533744.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203539755.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203543703.txt",
]

# Stopwords français étendu (incluant lettres isolées et contractions)
FRENCH_STOPWORDS = {
    # Lettres isolées et contractions
    'a', 'à', 'c', 'd', 'j', 'l', 'm', 'n', 's', 't', 'y', 'qu',
    # Articles et déterminants
    'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'au', 'aux',
    'ce', 'ces', 'cette', 'que', 'qui', 'pour', 'dans', 'sur', 'par', 'avec',
    # Adverbes et conjonctions
    'plus', 'pas', 'ne', 'se', 'son', 'sa', 'ses', 'ou', 'est', 'sont', 'être',
    'avoir', 'fait', 'faire', 'leur', 'leurs', 'nous', 'vous', 'ils', 'elles',
    'on', 'tout', 'tous', 'toute', 'toutes', 'comme', 'mais', 'aussi', 'si',
    'bien', 'même', 'peut', 'très', 'sans', 'entre', 'chez', 'donc', 'car',
    'où', 'dont', 'peu', 'moins', 'autre', 'autres', 'après', 'avant', 'alors',
    # Pronoms
    'je', 'tu', 'il', 'elle', 'moi', 'toi', 'lui', 'eux', 'notre', 'votre',
    'mon', 'ton', 'mes', 'tes', 'nos', 'vos', 'ma', 'ta', 'cela', 'ça',
    # Verbes auxiliaires et modaux
    'quand', 'été', 'était', 'ont', 'faut', 'doit', 'peuvent', 'peut',
    'encore', 'toujours', 'fois', 'souvent', 'depuis', 'vers', 'sous', 'ainsi',
    'lors', 'quel', 'quelle', 'quels', 'quelles', 'chaque', 'certain', 'certains',
    'certaine', 'certaines', 'quelques', 'plusieurs', 'beaucoup', 'trop', 'assez',
    'tant', 'tel', 'telle', 'tels', 'telles', 'non', 'oui', 'là', 'ici', 'hui',
    'aujourd', 'parce', 'puisque', 'lorsque', 'ceux', 'celle', 'celles', 'celui',
    # Termes génériques
    'an', 'ans', 'jour', 'jours', 'mois', 'année', 'années', 'etc', 'ex',
    # Autres mots vides fréquents
    'soit', 'va', 'être', 'avoir', 'cet', 'ces', 'comment', 'pourquoi',
}


def extract_verbatims_from_file(filepath):
    """Extrait les verbatims d'un fichier JSON MCP."""
    verbatims = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            # Le format est un JSON array avec schema [{type: string, text: string}]
            data = json.loads(content)
            # data[0] contient le texte avec les résultats SQL
            if isinstance(data, list) and len(data) > 0:
                text_content = data[0].get('text', '')
                # Parser le JSON imbriqué
                inner_data = json.loads(text_content)
                if inner_data.get('success') and 'data' in inner_data:
                    rows = inner_data['data'].get('rows', [])
                    for row in rows:
                        vt = row.get('value_text', '')
                        if vt and len(vt.strip()) >= 5:
                            verbatims.append(vt.strip())
    except Exception as e:
        print(f"Erreur lecture {filepath}: {e}")
    return verbatims


def compute_tfidf(verbatims, n_top=25):
    """Calcule TF-IDF sur les verbatims."""
    # Calcul min_df adaptatif
    n_docs = len(verbatims)
    if n_docs > 50000:
        min_df = 50
    elif n_docs > 10000:
        min_df = 20
    else:
        min_df = 5

    print(f"Paramètres TF-IDF: n_docs={n_docs}, min_df={min_df}, max_df=0.5, ngram_range=(1,3)")

    # TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=min_df,
        max_df=0.5,
        max_features=1000,
        stop_words=list(FRENCH_STOPWORDS),
        # Minimum 2 caractères pour éviter les lettres isolées
        token_pattern=r'\b[a-zA-ZàâäéèêëïîôùûüÿœæçÀÂÄÉÈÊËÏÎÔÙÛÜŸŒÆÇ]{2,}\b'
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(verbatims)
        feature_names = vectorizer.get_feature_names_out()

        # Score moyen par terme
        mean_scores = np.asarray(tfidf_matrix.mean(axis=0)).flatten()

        # Nombre de documents contenant chaque terme
        doc_counts = np.asarray((tfidf_matrix > 0).sum(axis=0)).flatten()

        # Créer liste de termes avec scores
        terms_data = []
        for idx, term in enumerate(feature_names):
            terms_data.append({
                'term': term,
                'tfidf_score': float(mean_scores[idx]),
                'doc_count': int(doc_counts[idx])
            })

        # Trier par score TF-IDF décroissant
        terms_data.sort(key=lambda x: x['tfidf_score'], reverse=True)

        return terms_data[:n_top]
    except Exception as e:
        print(f"Erreur TF-IDF: {e}")
        return []


def format_markdown(terms, total_verbatims):
    """Formate les résultats en markdown."""
    if not terms:
        return "Aucun terme trouvé."

    # Ligne principale: 10 premiers termes
    top_10 = terms[:10]
    main_line = " --- ".join([f"**{t['term']}** ({t['doc_count']:,})" for t in top_10])

    # Termes complémentaires: 10 suivants
    next_10 = terms[10:20]
    if next_10:
        complementary = ", ".join([f"{t['term']} ({t['doc_count']:,})" for t in next_10])
    else:
        complementary = "(aucun)"

    # 5 derniers (21-25)
    last_5 = terms[20:25]
    if last_5:
        extra = ", ".join([f"{t['term']} ({t['doc_count']:,})" for t in last_5])
    else:
        extra = ""

    markdown = f"""## TF-IDF Thématique Environnement

**Total verbatims analysés:** {total_verbatims:,}

### Top 10 termes (TF-IDF pondéré)

{main_line}

### Termes complémentaires (rang 11-20)

{complementary}
"""
    if extra:
        markdown += f"""
### Autres termes significatifs (rang 21-25)

{extra}
"""

    return markdown


def main():
    print("=" * 60)
    print("Extraction et calcul TF-IDF - Thématique Environnement")
    print("=" * 60)

    # Extraction des verbatims
    all_verbatims = []
    for i, filepath in enumerate(TEMP_FILES):
        print(f"Lecture fichier {i+1}/{len(TEMP_FILES)}...")
        verbatims = extract_verbatims_from_file(filepath)
        print(f"  -> {len(verbatims)} verbatims extraits")
        all_verbatims.extend(verbatims)

    print(f"\nTotal verbatims extraits: {len(all_verbatims):,}")

    # Calcul TF-IDF
    print("\nCalcul TF-IDF en cours...")
    top_terms = compute_tfidf(all_verbatims, n_top=25)

    # Afficher les résultats
    print("\n" + "=" * 60)
    print("TOP 25 TERMES TF-IDF")
    print("=" * 60)
    for i, t in enumerate(top_terms, 1):
        print(f"{i:2}. {t['term']:40} score={t['tfidf_score']:.6f}  docs={t['doc_count']:,}")

    # Générer le markdown
    markdown_output = format_markdown(top_terms, len(all_verbatims))
    print("\n" + "=" * 60)
    print("MARKDOWN OUTPUT")
    print("=" * 60)
    print(markdown_output)

    # Sauvegarder
    output_path = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/environnement_tfidf.json"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            'total_verbatims': len(all_verbatims),
            'top_terms': top_terms
        }, f, ensure_ascii=False, indent=2)
    print(f"\nRésultats sauvegardés dans: {output_path}")

    return markdown_output, len(all_verbatims)


if __name__ == "__main__":
    main()
