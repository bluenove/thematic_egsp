#!/usr/bin/env python3
"""
Calcul TF-IDF pour la thématique Conditions de Travail (pros uniquement)
Sans dépendance sklearn - parsing corrigé
"""

import json
import re
import math
from collections import Counter

# Fichiers extraits par MCP
FILES = [
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203470537.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203477816.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203482369.txt",
    "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203484586.txt",
]

# Stopwords français enrichis
STOPWORDS_FR = {
    'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'en', 'à', 'au', 'aux',
    'ce', 'ces', 'cette', 'que', 'qui', 'quoi', 'dont', 'où', 'pour', 'par', 'sur',
    'avec', 'sans', 'dans', 'mais', 'ou', 'donc', 'ni', 'car', 'ne', 'pas', 'plus',
    'est', 'sont', 'être', 'avoir', 'fait', 'faire', 'il', 'elle', 'ils', 'elles',
    'nous', 'vous', 'je', 'tu', 'on', 'se', 'son', 'sa', 'ses', 'leur', 'leurs',
    'mon', 'ma', 'mes', 'ton', 'ta', 'tes', 'notre', 'votre', 'tout', 'tous', 'toutes',
    'très', 'bien', 'aussi', 'même', 'comme', 'peu', 'trop', 'entre', 'peut', 'si',
    'y', 'c', 'd', 'j', 'l', 'm', 'n', 's', 't', 'qu', 'ai', 'as', 'a', 'avons', 'avez', 'ont',
    'suis', 'es', 'sommes', 'êtes', 'été', 'étant', 'sera', 'serait', 'seraient',
    'faut', 'doit', 'peut', 'veut', 'va', 'vont', 'ça', 'cela', 'celui', 'celle',
    'ceux', 'celles', 'ci', 'là', 'ici', 'alors', 'encore', 'toujours', 'jamais',
    'rien', 'autre', 'autres', 'chaque', 'quelque', 'quelques', 'plusieurs', 'certains',
    'certaines', 'certain', 'certaine', 'quand', 'comment', 'pourquoi', 'parce',
    'car', 'soit', 'depuis', 'avant', 'après', 'vers', 'chez', 'sous', 'tant',
    'fois', 'déjà', 'non', 'oui', 'vraiment', 'beaucoup', 'etc', 'exemple', 'niveau',
    'notamment', 'ainsi', 'afin', 'travers', 'via', 'lors', 'face', 'vis', 'voire',
    'concernant', 'devrait', 'pourraient', 'devant', 'parfois', 'souvent',
    'ans', 'être', 'avoir', 'faire', 'aller', 'voir', 'venir', 'prendre', 'trouver',
    'donner', 'falloir', 'pouvoir', 'vouloir', 'savoir', 'mettre', 'passer', 'devoir',
    'rendre', 'partir', 'dire', 'tenir', 'sembler', 'laisser', 'rester', 'devenir',
    'permettre', 'suivre', 'croire', 'chercher', 'porter', 'entendre', 'appeler',
    'aujourd', 'hui', "aujourd'hui", 'plus', 'moins', 'très', 'trop', 'assez',
    'nos', 'mes', 'tes', 'vos', 'prise', 'rapport', 'compte', 'eux', 'lui',
}


def load_verbatims_from_file(filepath):
    """Charge les verbatims depuis un fichier JSON MCP"""
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    verbatims = []
    for item in data:
        if item.get("type") == "text":
            text_content = item.get("text", "")
            # Le texte contient un JSON stringifie
            try:
                inner_data = json.loads(text_content)
                if isinstance(inner_data, dict) and "data" in inner_data:
                    rows = inner_data["data"].get("rows", [])
                    for row in rows:
                        if "value_text" in row and row["value_text"]:
                            text = row["value_text"].strip()
                            if len(text) >= 5:
                                verbatims.append(text)
            except json.JSONDecodeError as e:
                print(f"  Erreur JSON: {e}")
                continue
    return verbatims


def tokenize(text):
    """Tokenise un texte en mots"""
    text = text.lower()
    text = re.sub(r'[^\w\sàâäéèêëïîôùûüçœ\'-]', ' ', text)
    words = text.split()
    # Filtrer stopwords et mots trop courts
    words = [w for w in words if len(w) >= 3 and w not in STOPWORDS_FR]
    return words


def get_ngrams(tokens, n):
    """Génère les n-grams"""
    if n == 1:
        return tokens
    ngrams = []
    for i in range(len(tokens) - n + 1):
        ngram = ' '.join(tokens[i:i+n])
        # Filtrer les n-grams commençant ou finissant par un stopword
        words = ngram.split()
        if words[0] not in STOPWORDS_FR and words[-1] not in STOPWORDS_FR:
            ngrams.append(ngram)
    return ngrams


def compute_tfidf(verbatims, n_top=25, min_df_ratio=0.001, max_df_ratio=0.5):
    """Calcule TF-IDF et retourne les top termes"""

    n_docs = len(verbatims)
    min_df = max(5, int(n_docs * min_df_ratio))
    max_df = int(n_docs * max_df_ratio)

    print(f"Corpus: {n_docs} documents")
    print(f"min_df: {min_df}, max_df: {max_df}")

    # Compteur de document frequency et term frequency totale
    doc_freq = Counter()
    term_freq = Counter()

    print("Tokenisation et comptage des n-grams...")
    for i, verbatim in enumerate(verbatims):
        if i % 5000 == 0:
            print(f"  Traitement {i}/{n_docs}...")

        tokens = tokenize(verbatim)

        # Collecter tous les n-grams (1, 2, 3)
        all_ngrams = set()
        for n in [1, 2, 3]:
            ngrams = get_ngrams(tokens, n)
            all_ngrams.update(ngrams)
            term_freq.update(ngrams)

        # Document frequency (chaque terme compte une fois par document)
        doc_freq.update(all_ngrams)

    print(f"Nombre total de termes uniques: {len(doc_freq)}")

    # Filtrer par min_df et max_df
    valid_terms = {term for term, count in doc_freq.items()
                   if min_df <= count <= max_df}

    print(f"Termes apres filtrage df: {len(valid_terms)}")

    # Calculer IDF pour chaque terme valide
    idf = {}
    for term in valid_terms:
        idf[term] = math.log(n_docs / (1 + doc_freq[term])) + 1  # Smooth IDF

    # Calculer TF-IDF moyen (TF normalisée * IDF)
    tfidf_scores = {}
    for term in valid_terms:
        tf = term_freq[term] / n_docs  # Moyenne par document
        tfidf_scores[term] = tf * idf[term]

    # Trier par score décroissant
    sorted_terms = sorted(tfidf_scores.items(), key=lambda x: x[1], reverse=True)

    # Top N termes
    results = []
    for term, score in sorted_terms[:n_top]:
        results.append({
            'term': term,
            'tfidf_score': round(score, 4),
            'doc_count': doc_freq[term]
        })

    return results


def format_markdown(results, total_verbatims, min_df):
    """Formate les résultats en markdown"""

    # 10 premiers termes - ligne principale
    main_terms = results[:10]
    main_line = " --- ".join([f"**{r['term']}** ({r['doc_count']:,})" for r in main_terms])

    # 10 termes suivants
    secondary_terms = results[10:20]
    secondary_line = " --- ".join([f"**{r['term']}** ({r['doc_count']:,})" for r in secondary_terms])

    # 5 derniers
    extra_terms = results[20:25]
    extra_line = " --- ".join([f"**{r['term']}** ({r['doc_count']:,})" for r in extra_terms])

    md = f"""## Analyse TF-IDF - Conditions de travail (professionnels)

**Corpus analyse** : {total_verbatims:,} verbatims

### Termes les plus saillants (Top 10)

{main_line}

### Termes complementaires (11-20)

{secondary_line}

### Termes additionnels (21-25)

{extra_line}

---
*Methode : TF-IDF n-grams 1-3, min_df adaptatif ({min_df}), max_df 0.5*
"""
    return md


def main():
    print("=" * 60)
    print("CALCUL TF-IDF - CONDITIONS DE TRAVAIL")
    print("=" * 60)

    print("\nChargement des verbatims...")
    all_verbatims = []

    for i, filepath in enumerate(FILES, 1):
        try:
            vbs = load_verbatims_from_file(filepath)
            print(f"  Fichier {i}: {len(vbs)} verbatims")
            all_verbatims.extend(vbs)
        except Exception as e:
            print(f"  Erreur fichier {i}: {e}")
            import traceback
            traceback.print_exc()

    print(f"\nTotal: {len(all_verbatims)} verbatims charges")

    if len(all_verbatims) == 0:
        print("ERREUR: Aucun verbatim charge!")
        return

    print("\nCalcul TF-IDF...")
    min_df = max(5, int(len(all_verbatims) * 0.001))
    results = compute_tfidf(all_verbatims, n_top=25)

    print("\n" + "=" * 60)
    print("RESULTATS TOP 25 TERMES")
    print("=" * 60)
    for i, r in enumerate(results, 1):
        print(f"{i:2}. {r['term']:35} | score={r['tfidf_score']:.4f} | docs={r['doc_count']:,}")

    # Markdown
    md_output = format_markdown(results, len(all_verbatims), min_df)
    print("\n" + "=" * 60)
    print("SORTIE MARKDOWN")
    print("=" * 60)
    print(md_output)

    return results, len(all_verbatims), md_output


if __name__ == "__main__":
    main()
