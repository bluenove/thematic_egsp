#!/usr/bin/env python3
"""
Script pour calculer TF-IDF sur les verbatims gouvernance extraits
"""

import json
import glob
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

# Fichiers specifiques gouvernance (extraction recente - timestamps 1771203456752 a 1771203564456)
# Chunks 0-130000 de la requete gouvernance context_ids 369, 396, 397, 404, 406, 439, 440
result_files = [
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203456752.txt",  # offset 0
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203460523.txt",  # offset 10000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203465451.txt",  # offset 20000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203470678.txt",  # offset 30000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203478051.txt",  # offset 40000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203483580.txt",  # offset 50000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203499658.txt",  # offset 60000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203510037.txt",  # offset 70000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203523419.txt",  # offset 80000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203534051.txt",  # offset 90000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203548622.txt",  # offset 100000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203552422.txt",  # offset 110000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203560549.txt",  # offset 120000
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203564456.txt",  # offset 130000
]

print(f"Nombre de fichiers trouves: {len(result_files)}")

# Extraire les verbatims
all_verbatims = []

for filepath in result_files:
    print(f"Lecture de {filepath.split('/')[-1]}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Parser le JSON
    try:
        data = json.loads(content)
        # Structure: [{"type": "text", "text": "{\"success\": true, \"data\": {\"rows\": [...], ...}}"}]
        if isinstance(data, list) and len(data) > 0:
            inner_text = data[0].get('text', '')
            inner_data = json.loads(inner_text)
            if inner_data.get('success') and 'data' in inner_data:
                rows = inner_data['data'].get('rows', [])
                for row in rows:
                    text = row.get('value_text', '')
                    if text and len(text.strip()) >= 5:
                        all_verbatims.append(text.strip())
    except Exception as e:
        print(f"  Erreur: {e}")

print(f"\nTotal verbatims extraits: {len(all_verbatims)}")

# Stopwords francais etendus
french_stopwords = [
    'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'a', 'au', 'aux',
    'ce', 'cette', 'ces', 'qui', 'que', 'qu', 'il', 'elle', 'ils', 'elles', 'on',
    'nous', 'vous', 'je', 'tu', 'son', 'sa', 'ses', 'leur', 'leurs', 'mon', 'ma',
    'mes', 'ton', 'ta', 'tes', 'notre', 'votre', 'nos', 'vos', 'se', 'ne', 'pas',
    'plus', 'pour', 'par', 'avec', 'sur', 'dans', 'est', 'sont', 'etre', 'avoir',
    'fait', 'faire', 'tout', 'tous', 'toute', 'toutes', 'comme', 'aussi', 'bien',
    'mais', 'ou', 'si', 'donc', 'car', 'ni', 'meme', 'sans', 'chez', 'entre',
    'vers', 'sous', 'apres', 'avant', 'depuis', 'pendant', 'jusqu', 'contre',
    'dont', 'quand', 'comment', 'pourquoi', 'parce', 'puisque', 'alors', 'donc',
    'ainsi', 'encore', 'toujours', 'jamais', 'souvent', 'parfois', 'tres', 'trop',
    'assez', 'peu', 'beaucoup', 'moins', 'tant', 'autant', 'autre', 'autres',
    'chaque', 'plusieurs', 'quelques', 'certains', 'certaines', 'aucun', 'aucune',
    'quoi', 'lequel', 'laquelle', 'lesquels', 'lesquelles', 'celui', 'celle',
    'ceux', 'celles', 'ci', 'ca', 'cela', 'moi', 'toi', 'lui', 'eux', 'soi',
    'ici', 'y', 'peut', 'peuvent', 'doit', 'doivent', 'faut', 'falloir', 'voir',
    'aller', 'venir', 'prendre', 'mettre', 'donner', 'passer', 'rester', 'devenir',
    'non', 'oui', 'etc', 'ex', 'via', 'd', 'l', 'n', 's', 'c', 'm', 't', 'j', 'qu',
    'sera', 'serait', 'soit', 'ete', 'etait', 'etaient', 'avait', 'avaient',
    'ai', 'as', 'ont', 'aura', 'aurait', 'auraient', 'ayant', 'eu', 'eut',
    'dit', 'dire', 'ceci', 'lors', 'afin', 'tel', 'telle', 'tels', 'telles',
    'celle', 'ceci', 'cet', 'cette', 'ces', 'fais', 'font', 'vont', 'va',
    'bon', 'bonne', 'bons', 'bonnes', 'mal', 'mauvais', 'mauvaise',
    'grand', 'grande', 'grands', 'grandes', 'petit', 'petite', 'petits', 'petites',
    'nouveau', 'nouvelle', 'nouveaux', 'nouvelles', 'premier', 'premiere',
    'dernier', 'derniere', 'seul', 'seule', 'seuls', 'seules',
    'etre', 'avoir', 'faire', 'pouvoir', 'vouloir', 'savoir', 'devoir',
    'aller', 'voir', 'venir', 'prendre', 'mettre', 'donner', 'partir',
    'penser', 'croire', 'trouver', 'sentir', 'connaitre', 'parler', 'tenir',
    # Mots generiques supplementaires
    'fois', 'chose', 'choses', 'facon', 'maniere', 'part', 'cas', 'lieu',
    'an', 'ans', 'jour', 'jours', 'temps', 'moment', 'fin', 'debut',
    'deja', 'vraiment', 'surtout', 'simplement', 'egalement', 'notamment',
    'effectivement', 'evidemment', 'certainement', 'probablement',
    'possible', 'impossible', 'necessaire', 'important', 'importante',
    'aujourd', 'hui', 'demain', 'hier', 'maintenant', 'actuellement',
    'exemple', 'niveau', 'point', 'vue', 'question', 'probleme', 'solution',
    'besoin', 'besoins', 'moyen', 'moyens', 'raison', 'cause', 'effet',
    'place', 'role', 'sens', 'forme', 'type', 'genre', 'sorte', 'espece',
    'permet', 'permettre', 'permettent', 'permet', 'permettant',
    'mise', 'oeuvre', 'compte', 'tenu', 'rapport', 'mesure', 'mesures',
    'annees', 'annee', 'mois', 'semaine', 'semaines', 'heure', 'heures',
    'partie', 'parties', 'ensemble', 'total', 'generale', 'general',
]

# Calculer TF-IDF
print("\nCalcul TF-IDF...")
# min_df adaptatif: 0.05% pour >100K verbatims = 0.0005
min_df_value = max(5, int(len(all_verbatims) * 0.0005))  # Au moins 5 documents
print(f"min_df adaptatif: {min_df_value} documents (0.05% de {len(all_verbatims)})")

vectorizer = TfidfVectorizer(
    ngram_range=(1, 3),
    min_df=min_df_value,
    max_df=0.5,
    max_features=500,
    stop_words=french_stopwords,
    lowercase=True,
    token_pattern=r'\b[a-zA-Zàâäéèêëïîôùûüç]{2,}\b'
)

try:
    tfidf_matrix = vectorizer.fit_transform(all_verbatims)
    feature_names = vectorizer.get_feature_names_out()

    # Calculer les scores TF-IDF moyens et les comptes de documents
    tfidf_scores = np.asarray(tfidf_matrix.mean(axis=0)).flatten()
    doc_counts = np.asarray((tfidf_matrix > 0).sum(axis=0)).flatten()

    # Creer un tableau avec termes, scores et counts
    term_data = list(zip(feature_names, tfidf_scores, doc_counts))

    # Trier par score TF-IDF
    term_data_sorted = sorted(term_data, key=lambda x: x[1], reverse=True)

    # Top 25 termes
    top_25 = term_data_sorted[:25]

    print("\n" + "="*80)
    print("TF-IDF GOUVERNANCE - TOP 25 TERMES")
    print("="*80)

    for i, (term, score, count) in enumerate(top_25, 1):
        print(f"{i:2}. {term:40} score={score:.6f}  count={int(count)}")

    # Format Markdown
    print("\n" + "="*80)
    print("FORMAT MARKDOWN")
    print("="*80)

    # Ligne principale: 10 premiers
    top_10 = top_25[:10]
    main_line = " --- ".join([f"**{t[0]}** ({int(t[2])})" for t in top_10])
    print(f"\n**Termes dominants (TF-IDF, n-grams 1-3):**")
    print(main_line)

    # Termes complementaires: 10 suivants
    next_10 = top_25[10:20]
    secondary_line = ", ".join([f"{t[0]} ({int(t[2])})" for t in next_10])
    print(f"\n**Termes complementaires:**")
    print(secondary_line)

    # Derniers 5
    if len(top_25) > 20:
        last_5 = top_25[20:25]
        tertiary_line = ", ".join([f"{t[0]} ({int(t[2])})" for t in last_5])
        print(f"\n**Autres termes significatifs:**")
        print(tertiary_line)

    print(f"\n**Total verbatims analyses: {len(all_verbatims)}**")

except Exception as e:
    print(f"Erreur TF-IDF: {e}")
    import traceback
    traceback.print_exc()
