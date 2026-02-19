#!/usr/bin/env python3
"""
Calcul TF-IDF exhaustif pour toutes les thématiques.
Extrait les formulations dominantes sur 100% des verbatims.
"""

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

# Mapping thématique -> context_ids
THEMES_CONTEXT_IDS = {
    "acces_soins": [361, 362, 396, 397, 439, 440],
    "conditions_travail": [404, 408, 409, 411, 412, 427, 429, 434],
    "efficience": [369, 396, 397, 404, 406, 427, 429, 439, 440],
    "environnement": [393, 397, 437, 440],
    "financement": [362, 365, 369, 396, 397, 404, 439, 440],
    "gouvernance": [369, 396, 397, 404, 406, 439, 440],
    "handicap": [402, 403, 434],
    "innovation": [396, 439],
    "prevention": [393, 394, 396, 437, 439],
    "risques_prevoyance": [402, 403, 434],
    "sante_mentale": [393, 394, 437],
    "sante_travail": [393, 394, 404, 437],
}

# Stopwords français étendus
STOPWORDS = {
    'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'à',
    'au', 'aux', 'ce', 'ces', 'il', 'ils', 'elle', 'elles', 'on', 'nous',
    'vous', 'je', 'tu', 'se', 'sa', 'son', 'ses', 'leur', 'leurs', 'qui',
    'que', 'quoi', 'dont', 'où', 'ou', 'ne', 'pas', 'plus', 'pour', 'par',
    'sur', 'avec', 'dans', 'est', 'sont', 'être', 'avoir', 'fait', 'faire',
    'été', 'ai', 'as', 'a', 'avons', 'avez', 'ont', 'suis', 'es', 'sommes',
    'êtes', 'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'cette', 'tout', 'tous',
    'toute', 'toutes', 'très', 'bien', 'aussi', 'mais', 'car', 'donc', 'si',
    'peut', 'faut', 'doit', 'comme', 'même', 'être', 'y', 'c', 'd', 'l',
    'n', 's', 'qu', 'j', 'm', 't', 'autre', 'autres', 'ça', 'cela',
    'quand', 'sans', 'non', 'oui', 'peu', 'trop', 'moins', 'beaucoup',
    'encore', 'alors', 'ainsi', 'après', 'avant', 'chez', 'contre', 'entre',
    'vers', 'sous', 'depuis', 'pendant', 'chaque', 'certains', 'certaines',
    'plusieurs', 'quelques', 'moi', 'toi', 'lui', 'eux', 'soi', 'ceux',
    'celles', 'celui', 'celle', 'lequel', 'laquelle', 'lesquels', 'lesquelles',
    'rien', 'personne', 'jamais', 'toujours', 'souvent', 'parfois',
    'etc', 'car', 'soit', 'via', 'fois', 'cas', 'bon', 'bonne', 'mal',
    'tant', 'tel', 'telle', 'tels', 'telles', 'voire', 'quel', 'quelle',
    'quels', 'quelles', 'lorsque', 'puisque', 'afin', 'lors', 'hors',
}


def simple_tokenize(text):
    """Tokenisation simple pour TF-IDF."""
    text = text.lower()
    text = re.sub(r'[^\w\sàâäéèêëïîôùûüÿçœæ]', ' ', text)
    tokens = text.split()
    return [t for t in tokens if len(t) > 2 and t not in STOPWORDS]


def ngrams(tokens, n):
    """Génère les n-grams."""
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def compute_tfidf(verbatims, ngram_range=(1, 3), top_n=30):
    """
    Calcule TF-IDF sur tous les verbatims.
    Retourne les top_n termes avec leur fréquence brute.
    """
    n_total = len(verbatims)
    if n_total == 0:
        return []

    # Adapter min_df au volume
    if n_total > 100000:
        min_df = int(n_total * 0.0005)  # 0.05%
    elif n_total > 50000:
        min_df = int(n_total * 0.001)  # 0.1%
    elif n_total > 10000:
        min_df = int(n_total * 0.002)  # 0.2%
    else:
        min_df = max(5, int(n_total * 0.005))

    max_df_ratio = 0.5  # Ignorer les termes dans plus de 50% des docs

    print(f"  Params: n_docs={n_total}, min_df={min_df}, ngrams={ngram_range}")

    # Tokenisation et n-grams par document
    docs_tokens = []
    term_raw_freq = Counter()  # Fréquence brute totale

    for v in verbatims:
        text = v.get("value_text", "") if isinstance(v, dict) else v
        if not text or len(text.strip()) < 5:
            continue
        tokens = simple_tokenize(text)
        all_ngrams = []
        for n in range(ngram_range[0], ngram_range[1] + 1):
            all_ngrams.extend(ngrams(tokens, n))
        docs_tokens.append(all_ngrams)
        term_raw_freq.update(all_ngrams)

    if not docs_tokens:
        return []

    n_docs = len(docs_tokens)
    max_df_count = int(max_df_ratio * n_docs)

    # Document frequency
    df = Counter()
    for doc_ngrams in docs_tokens:
        for ng in set(doc_ngrams):
            df[ng] += 1

    # Filtrer par df
    vocab = {ng for ng, count in df.items() if min_df <= count <= max_df_count}
    print(f"  Vocabulaire: {len(vocab)} termes (sur {len(df)} uniques)")

    # Calculer TF-IDF
    tfidf_scores = Counter()
    for doc_ngrams in docs_tokens:
        tf = Counter(ng for ng in doc_ngrams if ng in vocab)
        doc_len = len(doc_ngrams) if doc_ngrams else 1
        for ng, count in tf.items():
            tf_val = count / doc_len
            idf_val = math.log(n_docs / (1 + df[ng]))
            tfidf_scores[ng] += tf_val * idf_val

    # Top termes par TF-IDF, avec fréquence brute
    top_terms = []
    for term, score in tfidf_scores.most_common(top_n * 2):  # Prendre plus pour filtrer
        raw_count = term_raw_freq[term]
        top_terms.append({
            "term": term,
            "tfidf_score": round(score, 4),
            "raw_count": raw_count
        })

    # Retourner les top_n
    return top_terms[:top_n]


def format_for_markdown(tfidf_results, top_n=10):
    """
    Formate les résultats TF-IDF pour le markdown.
    Format: **terme** (count) --- **terme2** (count2) --- ...
    """
    main_terms = []
    complementary = []

    for i, item in enumerate(tfidf_results[:top_n]):
        main_terms.append(f"**{item['term']}** ({item['raw_count']:,})")

    for item in tfidf_results[top_n:top_n + 10]:
        complementary.append(f"**{item['term']}** ({item['raw_count']:,})")

    main_line = " --- ".join(main_terms)
    comp_line = ", ".join(complementary) if complementary else ""

    return main_line, comp_line


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python compute_tfidf_exhaustif.py <theme_key>")
        print("Themes:", list(THEMES_CONTEXT_IDS.keys()))
        sys.exit(1)

    theme = sys.argv[1]
    if theme not in THEMES_CONTEXT_IDS:
        print(f"Theme inconnu: {theme}")
        sys.exit(1)

    context_ids = THEMES_CONTEXT_IDS[theme]
    print(f"Theme: {theme}")
    print(f"Context IDs: {context_ids}")

    # Les verbatims doivent être chargés depuis un fichier JSON
    # Ce script sera appelé après extraction via MCP
    verbatims_file = Path(f"output/{theme}_verbatims.json")
    if not verbatims_file.exists():
        print(f"Fichier non trouvé: {verbatims_file}")
        print("Extraire d'abord les verbatims via MCP")
        sys.exit(1)

    with open(verbatims_file) as f:
        verbatims = json.load(f)

    print(f"Verbatims chargés: {len(verbatims)}")

    results = compute_tfidf(verbatims, ngram_range=(1, 3), top_n=25)

    main_line, comp_line = format_for_markdown(results)

    print("\n=== Formulations dominantes (TF-IDF exhaustif) ===\n")
    print(main_line)
    print(f"\nTermes complémentaires : {comp_line}")

    # Sauvegarder les résultats
    output_file = Path(f"output/{theme}_tfidf.json")
    output_file.parent.mkdir(exist_ok=True)
    with open(output_file, 'w') as f:
        json.dump({
            "theme": theme,
            "n_verbatims": len(verbatims),
            "context_ids": context_ids,
            "tfidf_results": results,
            "markdown_main": main_line,
            "markdown_complementary": comp_line
        }, f, ensure_ascii=False, indent=2)

    print(f"\nRésultats sauvegardés: {output_file}")
