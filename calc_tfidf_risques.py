#!/usr/bin/env python3
"""Calculate TF-IDF for risques_prevoyance theme."""
import json
import math
import re
from collections import Counter

# Charger les données depuis les fichiers temporaires
file1 = "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203502848.txt"
file2 = "/Users/kristy/.claude/projects/-Volumes-Extreme-SSD-bluenove-2025-Recherche-test1102/70b0b8e3-a484-4ac8-8562-cd79c9842d25/tool-results/mcp-pg-mt-execute_sql-1771203510338.txt"

def load_verbatims_from_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    # Le format est [{type: string, text: string}] où text contient le JSON des résultats
    text_content = data[0]['text']
    result = json.loads(text_content)
    if result.get('success') and 'data' in result:
        return result['data']['rows']
    return []

verbatims1 = load_verbatims_from_file(file1)
verbatims2 = load_verbatims_from_file(file2)
all_verbatims = verbatims1 + verbatims2

print(f"Total verbatims: {len(all_verbatims)}")
print(f"  - Chunk 1: {len(verbatims1)}")
print(f"  - Chunk 2: {len(verbatims2)}")

# Tokenisation simple
def simple_tokenize(text):
    text = text.lower()
    text = re.sub(r'[^\w\sàâäéèêëïîôùûüÿçœæ]', ' ', text)
    tokens = text.split()
    stopwords = {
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
    }
    return [t for t in tokens if len(t) > 2 and t not in stopwords]

def ngrams(tokens, n):
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]

# Paramètres TF-IDF
n_total = len(all_verbatims)
ngram_min, ngram_max = 1, 3
max_df_ratio = 0.5

# min_df adaptatif
if n_total > 50000:
    min_df = max(3, int(n_total * 0.001))
elif n_total > 10000:
    min_df = max(3, int(n_total * 0.002))
elif n_total > 1000:
    min_df = max(3, 5)
else:
    min_df = 3

print(f"\nTF-IDF params: n_docs={n_total}, min_df={min_df}, max_df={max_df_ratio}, ngrams={ngram_min}-{ngram_max}")

# Construire le vocabulaire par document
docs_tokens = []
for v in all_verbatims:
    text = v.get("value_text", "")
    if not text:
        continue
    tokens = simple_tokenize(text)
    all_ngrams = []
    for n in range(ngram_min, ngram_max + 1):
        all_ngrams.extend(ngrams(tokens, n))
    docs_tokens.append(all_ngrams)

n_docs = len(docs_tokens)
max_df_count = int(max_df_ratio * n_docs)

print(f"Documents tokenisés: {n_docs}")

# Document frequency
df = Counter()
for doc_ngrams in docs_tokens:
    for ng in set(doc_ngrams):
        df[ng] += 1

# Filtrer par df
vocab = {ng for ng, count in df.items() if min_df <= count <= max_df_count}
print(f"Vocabulaire filtré: {len(vocab)} termes (sur {len(df)} uniques)")

# TF-IDF
tfidf_scores = Counter()
for doc_ngrams in docs_tokens:
    tf = Counter(ng for ng in doc_ngrams if ng in vocab)
    doc_len = len(doc_ngrams) if doc_ngrams else 1
    for ng, count in tf.items():
        tf_val = count / doc_len
        idf_val = math.log(n_docs / (1 + df[ng]))
        tfidf_scores[ng] += tf_val * idf_val

# Top 25 features avec leur count (df)
top25 = tfidf_scores.most_common(25)

print(f"\n=== TOP 25 TF-IDF ===")
for i, (term, score) in enumerate(top25, 1):
    print(f"{i:2}. {term} (count={df[term]}, score={score:.4f})")

# Formatage markdown
top10 = top25[:10]
next10 = top25[10:20]
rest5 = top25[20:25]

# Ligne principale (10 premiers)
line1_parts = [f"**{term}** ({df[term]})" for term, score in top10]
line1 = " --- ".join(line1_parts)

# Termes complémentaires (10 suivants)
line2_parts = [f"{term} ({df[term]})" for term, score in next10]
line2 = " --- ".join(line2_parts)

# Reste (5 derniers)
line3_parts = [f"{term} ({df[term]})" for term, score in rest5]
line3 = " --- ".join(line3_parts)

print("\n\n=== MARKDOWN FORMATÉ ===")
print("### TF-IDF - Formulations dominantes")
print(f"\n**Top 10** : {line1}")
print(f"\n*Termes complémentaires* : {line2}")
print(f"\n*Suite* : {line3}")
print(f"\n**Total verbatims analysés** : {n_total}")
