#!/usr/bin/env python3
"""Calcul TF-IDF exhaustif pour la thematique Efficience.

Charge les verbatims extraits par chunks depuis les fichiers MCP et calcule TF-IDF.
"""

import json
import math
import re
from collections import Counter
from pathlib import Path

# Fichiers contenant les chunks extraits (14 fichiers de 10K verbatims chacun)
TOOL_RESULTS_DIR = Path("/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results")

# Les 14 fichiers specifiques a l'extraction Efficience (timestamps 1771203459711 a 1771203596228)
EFFICIENCE_FILES = [
    "mcp-pg-mt-execute_sql-1771203459711.txt",
    "mcp-pg-mt-execute_sql-1771203472061.txt",
    "mcp-pg-mt-execute_sql-1771203486972.txt",
    "mcp-pg-mt-execute_sql-1771203500796.txt",
    "mcp-pg-mt-execute_sql-1771203507219.txt",
    "mcp-pg-mt-execute_sql-1771203523416.txt",
    "mcp-pg-mt-execute_sql-1771203531664.txt",
    "mcp-pg-mt-execute_sql-1771203543061.txt",
    "mcp-pg-mt-execute_sql-1771203554542.txt",
    "mcp-pg-mt-execute_sql-1771203566115.txt",
    "mcp-pg-mt-execute_sql-1771203580715.txt",
    "mcp-pg-mt-execute_sql-1771203587391.txt",
    "mcp-pg-mt-execute_sql-1771203593653.txt",
    "mcp-pg-mt-execute_sql-1771203596228.txt",
]

# Mapping des context_ids vers les segments (en strings car les donnees sont en string)
CONTEXT_IDS_CITOYENS = ['369', '396', '397']
CONTEXT_IDS_PROS = ['404', '406', '427', '429', '439', '440']


def load_verbatims_from_file(filepath):
    """Charge les verbatims depuis un fichier de resultat MCP."""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Le format est: [{"type": "text", "text": "JSON_RESPONSE"}]
    if isinstance(data, list) and len(data) > 0 and 'text' in data[0]:
        inner_json = json.loads(data[0]['text'])
        if 'data' in inner_json and 'rows' in inner_json['data']:
            return inner_json['data']['rows']
    return []


def simple_tokenize(text):
    """Tokenisation simple pour TF-IDF."""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    tokens = text.split()

    # Stopwords francais
    stopwords = {
        'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'a',
        'au', 'aux', 'ce', 'ces', 'il', 'ils', 'elle', 'elles', 'on', 'nous',
        'vous', 'je', 'tu', 'se', 'sa', 'son', 'ses', 'leur', 'leurs', 'qui',
        'que', 'quoi', 'dont', 'ou', 'ne', 'pas', 'plus', 'pour', 'par',
        'sur', 'avec', 'dans', 'est', 'sont', 'etre', 'avoir', 'fait', 'faire',
        'ete', 'ai', 'as', 'avons', 'avez', 'ont', 'suis', 'es', 'sommes',
        'etes', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'cette', 'tout', 'tous',
        'toute', 'toutes', 'tres', 'bien', 'aussi', 'mais', 'car', 'donc', 'si',
        'peut', 'faut', 'doit', 'comme', 'meme', 'etre', 'c', 'd', 'l',
        'n', 's', 'qu', 'j', 'm', 't', 'autre', 'autres', 'ca', 'cela',
        'etre', 'avoir', 'etre', 'y', 'etre', 'avoir', 'plus', 'moins', 'peu',
        'beaucoup', 'tres', 'trop', 'assez', 'encore', 'deja', 'toujours', 'jamais',
        'souvent', 'parfois', 'ici', 'la', 'ou', 'quand', 'comment', 'pourquoi',
        'parce', 'puisque', 'depuis', 'pendant', 'avant', 'apres', 'entre', 'vers',
        'chez', 'contre', 'sans', 'sous', 'devant', 'derriere', 'dedans', 'dehors',
        'pres', 'loin', 'autour', 'travers', 'afin', 'alors', 'ainsi', 'car',
        'cependant', 'certes', 'donc', 'ensuite', 'enfin', 'grace', 'lorsque',
        'malgre', 'neanmoins', 'or', 'puis', 'sinon', 'soit', 'toutefois',
    }

    return [t for t in tokens if len(t) > 2 and t not in stopwords]


def ngrams(tokens, n):
    """Genere les n-grams."""
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def compute_tfidf(verbatims, ngram_min=1, ngram_max=3, min_df_ratio=0.0005, max_df_ratio=0.5, max_features=25):
    """Calcule TF-IDF sur les verbatims."""
    n_total = len(verbatims)
    min_df = max(5, int(n_total * min_df_ratio))

    print(f"  Params: n_docs={n_total}, min_df={min_df} ({min_df_ratio*100:.2f}%), max_df={max_df_ratio}")

    # Tokeniser et creer les n-grams par document
    docs_tokens = []
    for v in verbatims:
        text = v.get('value_text', '')
        if not text:
            continue
        tokens = simple_tokenize(text)
        all_ngrams = []
        for n in range(ngram_min, ngram_max + 1):
            all_ngrams.extend(ngrams(tokens, n))
        docs_tokens.append(all_ngrams)

    n_docs = len(docs_tokens)
    max_df_count = int(max_df_ratio * n_docs)

    print(f"  Documents tokenises: {n_docs}")

    # Document frequency
    df = Counter()
    for doc_ngrams in docs_tokens:
        for ng in set(doc_ngrams):
            df[ng] += 1

    print(f"  Vocabulaire initial: {len(df)} termes uniques")

    # Filtrer par df
    vocab = {ng for ng, count in df.items() if min_df <= count <= max_df_count}
    print(f"  Vocabulaire filtre: {len(vocab)} termes")

    # Calculer TF-IDF
    tfidf_scores = Counter()
    term_counts = Counter()  # Pour avoir les counts absolus

    for doc_ngrams in docs_tokens:
        tf = Counter(ng for ng in doc_ngrams if ng in vocab)
        doc_len = len(doc_ngrams) if doc_ngrams else 1
        for ng, count in tf.items():
            tf_val = count / doc_len
            idf_val = math.log(n_docs / (1 + df[ng]))
            tfidf_scores[ng] += tf_val * idf_val
            term_counts[ng] += count

    # Top features avec leurs counts
    top = tfidf_scores.most_common(max_features)
    results = []
    for term, score in top:
        results.append({
            'term': term,
            'score': round(score, 4),
            'count': term_counts[term],
            'df': df[term]
        })

    return results


def main():
    print("=" * 60)
    print("CALCUL TF-IDF EXHAUSTIF - THEMATIQUE EFFICIENCE")
    print("=" * 60)

    # Charger tous les verbatims
    all_verbatims = []
    for filename in EFFICIENCE_FILES:
        filepath = TOOL_RESULTS_DIR / filename
        if filepath.exists():
            verbatims = load_verbatims_from_file(filepath)
            print(f"  Charge {len(verbatims):,} verbatims depuis {filename}")
            all_verbatims.extend(verbatims)
        else:
            print(f"  ATTENTION: Fichier non trouve - {filename}")

    print(f"\n  TOTAL: {len(all_verbatims):,} verbatims charges")

    # Calculer TF-IDF
    print("\n" + "-" * 60)
    print("CALCUL TF-IDF (n-grams 1-3, min_df 0.05%, max_df 50%)")
    print("-" * 60)

    results = compute_tfidf(
        all_verbatims,
        ngram_min=1,
        ngram_max=3,
        min_df_ratio=0.0005,  # 0.05%
        max_df_ratio=0.5,
        max_features=25
    )

    # Formater en markdown
    print("\n" + "=" * 60)
    print("RESULTATS TF-IDF - TOP 25")
    print("=" * 60)

    # Ligne principale (top 10)
    top10 = results[:10]
    top10_formatted = " --- ".join([f"**{r['term']}** ({r['count']:,})" for r in top10])

    # Termes complementaires (10 suivants)
    top20 = results[10:20]
    top20_formatted = ", ".join([f"{r['term']} ({r['count']:,})" for r in top20])

    # Termes additionnels (5 derniers)
    top25 = results[20:25]
    top25_formatted = ", ".join([f"{r['term']} ({r['count']:,})" for r in top25])

    print("\n### Formulations dominantes (TF-IDF)\n")
    print(top10_formatted)
    print(f"\n*Termes complementaires* : {top20_formatted}")
    print(f"\n*Termes additionnels* : {top25_formatted}")

    # Sauvegarder les resultats
    output_path = Path("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/efficience_full/tfidf_exhaustif.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_data = {
        'theme': 'efficience',
        'total_verbatims': len(all_verbatims),
        'tfidf_results': results
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"\n  Resultats sauvegardes dans: {output_path}")

    # Sauvegarder aussi les verbatims complets par segment
    verbatims_output_path = Path("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/efficience/verbatims_efficience_complet.json")
    verbatims_output_path.parent.mkdir(parents=True, exist_ok=True)

    # Separer par segment
    citoyens = [v for v in all_verbatims if v.get('context_id') in CONTEXT_IDS_CITOYENS]
    pros = [v for v in all_verbatims if v.get('context_id') in CONTEXT_IDS_PROS]

    verbatims_data = {
        'citoyens': citoyens,
        'professionnels': pros
    }

    with open(verbatims_output_path, 'w', encoding='utf-8') as f:
        json.dump(verbatims_data, f, ensure_ascii=False, indent=2)

    print(f"  Verbatims sauvegardes: {len(citoyens):,} citoyens + {len(pros):,} pros")
    print(f"  Fichier: {verbatims_output_path}")

    return results, len(all_verbatims)


if __name__ == "__main__":
    main()
