# Recommandations ML/NLP pour l'analyse de verbatims -- Etats Generaux de la Sante

## Synthese du contexte technique

### Base de donnees exploree (PostgreSQL, MCP pg-mt)

| Table | Role | Volume |
|-------|------|--------|
| `analyse_formatteddata` | Verbatims bruts (`value_text`), lies a un `participant_id` et un `context_id` | ~2,4M lignes (dont texte non vide), longueur moyenne 52 caracteres, max 4043 |
| `analyse_formatteddataembeddings` | Embeddings pre-calcules (`text-embedding-ada-002`, dim 1536) au format JSONB | ~345k lignes |
| `analyse_semanticanalysis` | Analyses semantiques par question/thematique (etats : initial, clustered, classified) | 532 analyses (20 classified, 2 clustered) |
| `analyse_semanticgroup` | Groupes semantiques hierarchiques (parent/enfant), lies a une `semantic_analysis_id` | 1303 groupes (705 top-level, 598 enfants) |
| `analyse_semanticgroup_validated_formatted_data` | Table de jointure : verbatims valides par groupe semantique | Junction table |
| `analyse_semantickeyword` | Mots-cles associes aux groupes semantiques | Lies aux groupes |
| `analyse_segmentationcategory` / `analyse_segmentation` | Segmentation des participants (genre, age, lieu, statut citoyen/professionnel) | Categories : "Vous etes", "Votre genre", "Votre age", etc. |
| `analyse_participantprofile_segmentations` | Jointure profil participant <-> segmentation | ~62k citoyens, ~12k professionnels |

### Chemin de jointure pour l'analyse segmentee
```
analyse_formatteddata (participant_id)
  -> analyse_participantprofile (participant_id)
    -> analyse_participantprofile_segmentations (participantprofile_id)
      -> analyse_segmentation (segmentation_id)
        -> analyse_segmentationcategory (category_id)
```
Repartition : ~1,79M verbatims citoyens / ~447k verbatims professionnels.

### Constats cles
1. **Embeddings deja disponibles** pour ~345k verbatims (ada-002, dim 1536) -- un atout majeur a exploiter immediatement.
2. **Groupes semantiques** deja structures en hierarchie avec verbatims valides -- base solide pour l'analyse supervisee.
3. **Verbatims courts en majorite** (mediane probable < 50 caracteres) : beaucoup de reponses pre-formulees ou a choix multiples. Les verbatims longs (>100 caracteres) sont les plus riches pour l'analyse qualitative.
4. **Segmentation citoyen/professionnel** operationnelle via le chemin de jointure identifie.

---

## PRIORITE 1 -- Quick Wins (1-2 semaines chacun)

---

### R1. Selection intelligente de verbatims par representativite (remplacer ORDER BY RANDOM)

**Technique** : Selection basee sur les embeddings -- calcul du centroide de chaque cluster/groupe semantique, puis selection des verbatims les plus proches du centroide (representatifs) et les plus eloignes (atypiques/signaux faibles).

**Blocs cibles** : Blocs 7 et 9 (verbatims representatifs)

**Implementation** :
```python
# Stack : numpy, scikit-learn, psycopg2/sqlalchemy
import numpy as np
from sklearn.metrics.pairwise import cosine_distances

# 1. Extraire les embeddings d'un groupe semantique
# SELECT fde.embeddings, fd.value_text, fd.id
# FROM analyse_formatteddataembeddings fde
# JOIN analyse_formatteddata fd ON fd.value_text = fde.text
# JOIN analyse_semanticgroup_validated_formatted_data sgvfd
#   ON sgvfd.formatteddata_id = fd.id
# WHERE sgvfd.semanticgroup_id = {group_id}

# 2. Calculer le centroide
embeddings_matrix = np.array([e['text-embedding-ada-002']['1536'] for e in embeddings])
centroid = embeddings_matrix.mean(axis=0)

# 3. Distance de chaque verbatim au centroide
distances = cosine_distances(embeddings_matrix, centroid.reshape(1, -1)).flatten()

# 4. Selection
#    - Top-K les plus proches = representatifs du consensus
#    - Top-K les plus eloignes = signaux faibles / atypiques
#    - Filtrer : LENGTH(value_text) > 80 pour exclure les reponses trop courtes
representative_indices = np.argsort(distances)[:k]
outlier_indices = np.argsort(distances)[-k:]
```

**Donnees d'entree** :
- `analyse_formatteddataembeddings.embeddings` (ada-002, 1536 dim)
- `analyse_formatteddata.value_text` et `id`
- `analyse_semanticgroup_validated_formatted_data` (jointure groupe -> verbatim)

**Sortie attendue** : Pour chaque groupe semantique, un JSON :
```json
{
  "group_id": 777,
  "group_name": "Conseil et accompagnement individualises",
  "representative_verbatims": [
    {"id": 12345, "text": "...", "distance_to_centroid": 0.12},
    ...
  ],
  "outlier_verbatims": [
    {"id": 67890, "text": "...", "distance_to_centroid": 0.89},
    ...
  ]
}
```

**Effort** : FAIBLE -- les embeddings existent deja, c'est essentiellement du calcul numpy.

**Gain** : ELEVE -- transforme la selection de verbatims d'aleatoire a systematique. Les verbatims selectionnes seront veritablement illustratifs des tendances, pas anecdotiques. Elimine le biais de la selection manuelle.

---

### R2. Analyse de tonalite / registre discursif par LLM

**Technique** : Classification zero-shot ou few-shot via Claude API pour attribuer a chaque verbatim un registre parmi : `revendicatif`, `constructif/propositionnel`, `pragmatique`, `temoignage_vecu`, `inquietude/crainte`, `satisfaction`, `indignation`, `factuel`.

**Blocs cibles** : Bloc 2 (tonalite, formulations dominantes), Blocs 4-5 (consensus/dissensus)

**Implementation** :
```python
# Stack : anthropic (Claude API), batch processing
import anthropic

client = anthropic.Anthropic()

SYSTEM_PROMPT = """Tu es un analyste de consultation citoyenne.
Classe chaque verbatim selon son registre discursif.
Reponds UNIQUEMENT en JSON: {"registre": "...", "intensite": 1-5}
Registres possibles: revendicatif, constructif, pragmatique,
temoignage_vecu, inquietude, satisfaction, indignation, factuel"""

# Traitement par batch de 20 verbatims pour optimiser le cout
def classify_batch(verbatims: list[dict]) -> list[dict]:
    prompt = "Classe ces verbatims:\n"
    for i, v in enumerate(verbatims):
        prompt += f"{i+1}. \"{v['text']}\"\n"

    response = client.messages.create(
        model="claude-sonnet-4-20250514",  # Bon rapport cout/qualite
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )
    return parse_json_response(response)

# Alternative open-source : camembert-base fine-tune sur un echantillon annote
# ou zero-shot avec tiiuae/falcon-7b-instruct
```

**Donnees d'entree** :
- `analyse_formatteddata.value_text` (filtrer `LENGTH > 50` pour ne garder que les reponses ouvertes substantielles)

**Sortie attendue** : Table enrichie ou nouvelle table :
```sql
CREATE TABLE analyse_verbatim_tonality (
    formatteddata_id BIGINT REFERENCES analyse_formatteddata(id),
    registre VARCHAR(50),       -- revendicatif, constructif, etc.
    intensite INTEGER,          -- 1 (neutre) a 5 (tres marque)
    confidence FLOAT,           -- score de confiance
    model_version VARCHAR(50),  -- traçabilite du modele
    created_at TIMESTAMP DEFAULT NOW()
);
```

**Effort** : FAIBLE a MOYEN -- le gros du travail est le prompt engineering et le traitement par batch. Pour ~90k verbatims substantiels, compter ~4500 appels API (batch de 20), soit environ 15-25 USD avec Claude Sonnet.

**Gain** : ELEVE -- permet de quantifier objectivement la tonalite par thematique ("63% des verbatims sur X sont revendicatifs vs 45% constructifs sur Y"). Alimente directement le bloc 2.

---

### R3. Comparaison statistique citoyens vs professionnels (cross-segment)

**Technique** : Tests statistiques (chi2, test exact de Fisher) sur la distribution des verbatims par groupe semantique entre segments. Calcul d'un "indice de surrepresentation" par segment et par theme.

**Blocs cibles** : Bloc 6 (focus par publics)

**Implementation** :
```python
# Stack : pandas, scipy.stats, sqlalchemy
import pandas as pd
from scipy.stats import chi2_contingency, fisher_exact
import numpy as np

# 1. Construire la table de contingence par groupe semantique
# Pour chaque semantic_group, compter le nb de verbatims citoyen vs professionnel

query = """
SELECT sg.id as group_id, sg.name as group_name,
       s.primary_name as segment,
       COUNT(DISTINCT sgvfd.formatteddata_id) as nb_verbatims
FROM analyse_semanticgroup sg
JOIN analyse_semanticgroup_validated_formatted_data sgvfd
  ON sgvfd.semanticgroup_id = sg.id
JOIN analyse_formatteddata fd ON fd.id = sgvfd.formatteddata_id
JOIN analyse_participantprofile pp ON pp.participant_id = fd.participant_id
JOIN analyse_participantprofile_segmentations pps
  ON pps.participantprofile_id = pp.id
JOIN analyse_segmentation s ON pps.segmentation_id = s.id
JOIN analyse_segmentationcategory sc ON s.category_id = sc.id
WHERE sc.primary_name LIKE '%Vous êtes%'
  AND sg.semantic_analysis_id = {analysis_id}
GROUP BY sg.id, sg.name, s.primary_name
"""

df = pd.read_sql(query, engine)
pivot = df.pivot_table(index='group_name', columns='segment',
                       values='nb_verbatims', fill_value=0)

# 2. Pour chaque groupe, calculer le ratio observe/attendu
total_citoyen = pivot['Citoyenne ou citoyen'].sum()
total_pro = pivot.iloc[:, 1].sum()  # professionnel
ratio_global = total_citoyen / total_pro

for group in pivot.index:
    obs_c = pivot.loc[group, 'Citoyenne ou citoyen']
    obs_p = pivot.iloc[pivot.index.get_loc(group), 1]
    ratio_local = obs_c / max(obs_p, 1)
    surrepresentation_pro = ratio_global / ratio_local  # > 1 = surrepresentation pro
    # Test chi2 pour significativite
    chi2, p_value, _, _ = chi2_contingency([[obs_c, obs_p],
                                             [total_citoyen - obs_c, total_pro - obs_p]])

# 3. Comparaison des embeddings moyens (distance inter-segments)
# Centroide citoyen vs centroide professionnel par groupe
from sklearn.metrics.pairwise import cosine_similarity
centroid_citoyen = embeddings_citoyens.mean(axis=0)
centroid_pro = embeddings_pros.mean(axis=0)
divergence = 1 - cosine_similarity([centroid_citoyen], [centroid_pro])[0][0]
```

**Donnees d'entree** :
- Chemin de jointure complet : `formatteddata` -> `participantprofile` -> `segmentation`
- `analyse_semanticgroup_validated_formatted_data`
- `analyse_formatteddataembeddings.embeddings`

**Sortie attendue** :
```json
{
  "analysis_id": 374,
  "cross_segment_results": [
    {
      "group_name": "Augmenter le nombre de specialistes",
      "citoyen_count": 1540, "pro_count": 400,
      "surrepresentation_index": 0.78,  // < 1 = surrepresentation pro
      "p_value": 0.001,
      "semantic_divergence": 0.15,  // distance cosinus inter-segments
      "interpretation": "Les professionnels surrepresentent ce theme (+22%) avec un discours sensiblement different (divergence 0.15)"
    }
  ]
}
```

**Effort** : FAIBLE -- c'est du SQL + scipy, pas de modele a entrainer.

**Gain** : ELEVE -- le bloc 6 passe d'une description qualitative a une analyse quantifiee avec significativite statistique. Les differences reelles sont separees du bruit.

---

## PRIORITE 2 -- Ameliorations structurantes (2-4 semaines chacune)

---

### R4. Detection automatique de consensus et dissensus

**Technique** : Approche multi-signaux combinant :
1. **Variance intra-cluster des embeddings** : faible variance = consensus, forte variance = dissensus
2. **Distribution des tonalites** (de R2) : homogenite = consensus, bimodalite = dissensus
3. **Analyse de contradiction** via LLM : identifier les paires de verbatims en opposition directe

**Blocs cibles** : Blocs 4 (consensus) et 5 (dissensus)

**Implementation** :
```python
# Stack : numpy, scikit-learn, anthropic, scipy
import numpy as np
from scipy.stats import entropy
from sklearn.metrics.pairwise import cosine_distances

# --- Signal 1 : Variance des embeddings par groupe ---
def compute_consensus_score(embeddings_matrix):
    """Score de 0 (dissensus total) a 1 (consensus parfait)"""
    centroid = embeddings_matrix.mean(axis=0)
    distances = cosine_distances(embeddings_matrix, centroid.reshape(1, -1)).flatten()
    # Normaliser par rapport a une baseline (distance moyenne globale)
    mean_dist = distances.mean()
    std_dist = distances.std()
    # Score : inverse de la dispersion normalisee
    return 1 / (1 + mean_dist + std_dist)

# --- Signal 2 : Entropie de la distribution des tonalites ---
def tonality_entropy(tonality_counts: dict) -> float:
    """Entropie haute = opinions variees (dissensus potentiel)"""
    values = np.array(list(tonality_counts.values()))
    return entropy(values / values.sum())

# --- Signal 3 : Detection de paires contradictoires via LLM ---
CONTRADICTION_PROMPT = """Voici des verbatims issus du meme theme d'une consultation citoyenne.
Identifie les PAIRES de verbatims qui expriment des positions contradictoires ou opposees.
Pour chaque paire, explique la nature de la tension.
Reponds en JSON: [{"verbatim_a": "...", "verbatim_b": "...", "tension": "..."}]"""

# Strategie : ne pas envoyer tous les verbatims
# Selectionner les plus eloignes du centroide (extremes du cluster)
# + echantillon stratifie par tonalite
extreme_indices = np.argsort(
    cosine_distances(embeddings, centroid.reshape(1, -1)).flatten()
)[-20:]  # 20 plus eloignes

# --- Signal 4 : Convergence inter-segments ---
# Utiliser la divergence citoyen/pro de R3 comme signal additionnel
# Faible divergence + faible variance = consensus fort
# Forte divergence OU forte variance = dissensus

# --- Combinaison ---
def classify_consensus_dissensus(group_id):
    emb_score = compute_consensus_score(embeddings)
    ton_entropy = tonality_entropy(tonalities)
    seg_divergence = compute_segment_divergence(group_id)

    # Score composite (ponderations ajustables)
    consensus_score = 0.4 * emb_score + 0.3 * (1 - ton_entropy) + 0.3 * (1 - seg_divergence)

    if consensus_score > 0.7:
        return "CONSENSUS_FORT"
    elif consensus_score > 0.5:
        return "CONSENSUS_MODERE"
    elif consensus_score > 0.3:
        return "DISSENSUS_MODERE"
    else:
        return "DISSENSUS_FORT"
```

**Donnees d'entree** :
- Embeddings (`analyse_formatteddataembeddings`)
- Tonalites (sortie de R2)
- Divergence inter-segments (sortie de R3)
- Verbatims bruts pour analyse LLM des contradictions

**Sortie attendue** :
```json
{
  "group_id": 534,
  "group_name": "La garantie pour tous de se faire soigner",
  "consensus_score": 0.82,
  "classification": "CONSENSUS_FORT",
  "signals": {
    "embedding_coherence": 0.85,
    "tonality_homogeneity": 0.78,
    "segment_convergence": 0.83
  },
  "convergence_narrative": "Citoyens et professionnels convergent fortement sur...",
  "contradictions": []  // vide si consensus
}
```

**Effort** : MOYEN -- necessite les sorties de R2 et R3 comme pre-requis, puis integration multi-signaux.

**Gain** : TRES ELEVE -- les blocs 4 et 5 deviennent objectifs et reproductibles. Actuellement, l'identification du consensus/dissensus repose sur l'intuition de l'analyste; cette approche la fonde sur des metriques.

---

### R5. Topic modeling avance avec BERTopic pour affiner les sous-themes

**Technique** : BERTopic avec embeddings CamemBERT ou les ada-002 existants, pour decouvrir des sous-themes fins que les groupes semantiques manuels n'ont pas captures. Particulierement utile pour les groupes "autres" (`is_other = true`).

**Blocs cibles** : Bloc 3 (enjeux majeurs), Bloc 2 (formulations dominantes)

**Implementation** :
```python
# Stack : bertopic, sentence-transformers (ou reutilisation ada-002),
#         hdbscan, umap-learn
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
import numpy as np

# Option A : Reutiliser les embeddings ada-002 existants (RECOMMANDE)
# Extraire depuis analyse_formatteddataembeddings
precomputed_embeddings = np.array(...)  # (N, 1536)

# Option B : Calculer avec un modele francais plus fin
# model = SentenceTransformer("dangvantuan/sentence-camembert-large")
# embeddings = model.encode(verbatims)

# Configuration BERTopic
from umap import UMAP
from hdbscan import HDBSCAN
from sklearn.feature_extraction.text import CountVectorizer
from bertopic.representation import KeyBERTInspired

umap_model = UMAP(
    n_neighbors=15, n_components=5, min_dist=0.0,
    metric='cosine', random_state=42
)
hdbscan_model = HDBSCAN(
    min_cluster_size=50,      # Ajuster selon volume
    min_samples=10,
    metric='euclidean',
    prediction_data=True
)
# Vectorizer francais avec stop words
vectorizer = CountVectorizer(
    stop_words=['les', 'des', 'une', 'pour', 'dans', 'que', 'qui',
                'est', 'par', 'plus', 'avec', 'sur', 'pas', 'sont',
                'cette', 'peut', 'tout', 'nous', 'mais', 'aussi'],
    ngram_range=(1, 3),
    min_df=5
)

# Representation enrichie
representation_model = KeyBERTInspired()

topic_model = BERTopic(
    umap_model=umap_model,
    hdbscan_model=hdbscan_model,
    vectorizer_model=vectorizer,
    representation_model=representation_model,
    language="french",
    calculate_probabilities=True,
    verbose=True
)

# Entrainer sur les verbatims d'une thematique
topics, probs = topic_model.fit_transform(verbatims, embeddings=precomputed_embeddings)

# Comparer avec les groupes semantiques existants
# Pour chaque topic BERTopic, calculer le recouvrement avec les semantic_groups
from sklearn.metrics import adjusted_rand_score
ari = adjusted_rand_score(semantic_group_labels, topics)
print(f"Concordance avec groupes existants : ARI = {ari:.2f}")

# Extraire les topics non couverts par les groupes existants
# = sous-themes emergents
```

**Donnees d'entree** :
- `analyse_formatteddata.value_text` (filtrer `LENGTH > 30`)
- `analyse_formatteddataembeddings.embeddings` (ada-002)
- `analyse_semanticgroup_validated_formatted_data` (pour comparaison)

**Sortie attendue** :
```json
{
  "analysis_id": 374,
  "bertopic_results": {
    "nb_topics": 35,
    "concordance_with_existing_groups_ari": 0.62,
    "novel_subtopics": [
      {
        "topic_id": 12,
        "keywords": ["teleconsultation", "numerique", "acces distance", "rural"],
        "size": 342,
        "closest_existing_group": "L'acces au soin",
        "overlap_ratio": 0.35,
        "representative_docs": ["...", "..."]
      }
    ],
    "existing_groups_to_split": [
      {
        "group_id": 744,
        "group_name": "L'acces au soin et qualite de la prise en charge",
        "suggested_splits": [
          {"sub_topic": "Deserts medicaux geographiques", "size": 450},
          {"sub_topic": "Delais d'attente excessifs", "size": 380},
          {"sub_topic": "Cout et reste a charge", "size": 220}
        ]
      }
    ]
  }
}
```

**Effort** : MOYEN -- BERTopic est rapide a deployer si les embeddings existent. L'effort principal est dans l'interpretation et la comparaison avec l'existant.

**Gain** : ELEVE -- permet de decouvrir des sous-themes non captures par le classement manuel, particulierement dans les categories "fourre-tout". Affine le bloc 3.

---

### R6. Extraction d'entites et de propositions concretes (NER + classification)

**Technique** : Combinaison de :
1. **NER francais** (CamemBERT-NER) pour extraire acteurs et institutions
2. **Classification LLM** pour categoriser les propositions (mesure legislative, action terrain, changement organisationnel, etc.)

**Blocs cibles** : Bloc 8 (pistes de solution), Bloc 3 (enjeux avec acteurs identifies)

**Implementation** :
```python
# Stack : transformers (CamemBERT-NER), anthropic (Claude API)
from transformers import pipeline

# --- NER : Extraction d'entites ---
ner_pipeline = pipeline(
    "ner",
    model="Jean-Baptiste/camembert-ner",
    tokenizer="Jean-Baptiste/camembert-ner",
    aggregation_strategy="simple"
)

def extract_entities(text):
    entities = ner_pipeline(text)
    return [
        {"text": e["word"], "label": e["entity_group"], "score": e["score"]}
        for e in entities if e["score"] > 0.7
    ]

# Resultat typique :
# "la Haute Autorite de Sante" -> ORG
# "les medecins generalistes" -> PER (a post-traiter en ROLE)
# "les zones rurales" -> LOC

# --- Classification de propositions via LLM ---
PROPOSAL_PROMPT = """Analyse ce verbatim d'une consultation citoyenne sur la sante.
Si le verbatim contient une PROPOSITION CONCRETE, extrais-la et classe-la.
Reponds en JSON:
{
  "contient_proposition": true/false,
  "proposition": "texte de la proposition reformulee",
  "categorie": "legislative|organisationnelle|financiere|technologique|comportementale|autre",
  "acteurs_concernes": ["liste des acteurs ou institutions mentionnes"],
  "niveau_action": "national|regional|local|individuel"
}"""

# Traitement par batch -- filtrer d'abord avec une heuristique
# Les verbatims contenant "il faut", "on devrait", "proposer de",
# "mettre en place", "creer", "renforcer" sont des candidats
import re
PROPOSAL_PATTERNS = re.compile(
    r'(il faudrait?|on devrait|je propose|mettre en place|'
    r'creer|renforcer|developper|supprimer|interdire|obliger|'
    r'permettre de|favoriser|encourager)',
    re.IGNORECASE
)

proposal_candidates = [v for v in verbatims if PROPOSAL_PATTERNS.search(v['text'])]
# Envoyer seulement les candidats au LLM -> reduit les couts de 60-70%
```

**Donnees d'entree** :
- `analyse_formatteddata.value_text` (verbatims longs, >80 caracteres)
- Idealement les verbatims deja classes dans des groupes semantiques lies aux "idees" et "propositions"

**Sortie attendue** :
```json
{
  "proposals": [
    {
      "formatteddata_id": 49307,
      "original_text": "Ameliorer la coordination entre prescripteurs...",
      "proposition": "Coordination prescripteurs via outils partages",
      "categorie": "organisationnelle",
      "acteurs": ["medecins", "pharmaciens", "infirmiers"],
      "institutions": ["HAS"],
      "niveau": "national",
      "nb_verbatims_similaires": 234
    }
  ],
  "aggregation_by_category": {
    "legislative": 1234,
    "organisationnelle": 2345,
    "financiere": 890,
    "technologique": 567,
    "comportementale": 345
  }
}
```

**Effort** : MOYEN -- NER est plug-and-play, classification LLM par batch a concevoir.

**Gain** : ELEVE -- le bloc 8 passe d'une liste de verbatims a un catalogue structure de propositions avec acteurs et niveau d'action. Directement exploitable pour les decideurs.

---

## PRIORITE 3 -- Ameliorations profondes (4-8 semaines)

---

### R7. Summarization hierarchique par cluster

**Technique** : Resume automatique en deux niveaux :
1. **Resume de cluster** : pour chaque groupe semantique, produire un resume de 3-5 phrases synthetisant les verbatims
2. **Meta-resume thematique** : agreger les resumes de clusters en un resume de thematique

Approche : Map-Reduce avec LLM (chunking des verbatims en groupes de 50-100, resume intermediaire, puis synthese finale).

**Blocs cibles** : Bloc 2 (analyse transverse), Bloc 3 (enjeux majeurs -- formulation)

**Implementation** :
```python
# Stack : anthropic (Claude API), tiktoken (comptage tokens)
import anthropic
from typing import List

client = anthropic.Anthropic()

# --- Niveau 1 : Resume par chunk de verbatims ---
def summarize_chunk(verbatims: List[str], group_name: str) -> str:
    prompt = f"""Voici {len(verbatims)} contributions citoyennes sur le theme
"{group_name}" issues d'une consultation nationale sur la sante.

Produis un resume analytique de 3-5 phrases qui :
- Identifie les idees principales exprimees
- Note les nuances et positions minoritaires
- Preserve le registre (revendicatif, constructif, etc.)
- Quantifie quand possible ("la majorite", "une partie", "quelques")

Verbatims :
""" + "\n".join([f"- {v}" for v in verbatims])

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text

# --- Niveau 2 : Meta-resume a partir des resumes intermediaires ---
def meta_summarize(chunk_summaries: List[str], group_name: str, total_count: int) -> str:
    prompt = f"""Voici {len(chunk_summaries)} resumes partiels representant
{total_count} contributions citoyennes sur le theme "{group_name}".

Produis une synthese finale de 5-8 phrases qui :
- Degage les tendances majeures
- Identifie les points de convergence et de divergence
- Quantifie les proportions relatives des positions
- Identifie les formulations recurrentes
- Note les signaux faibles ou positions atypiques

Resumes partiels :
""" + "\n\n".join([f"Partie {i+1}: {s}" for i, s in enumerate(chunk_summaries)])

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text

# --- Pipeline complet ---
def summarize_semantic_group(group_id: int, chunk_size: int = 80):
    verbatims = fetch_verbatims_for_group(group_id)

    # Strategie : echantillon stratifie plutot que tous les verbatims
    # Selectionner via R1 (representatifs + outliers + random)
    selected = select_stratified_sample(verbatims, n=min(500, len(verbatims)))

    # Map : resume par chunk
    chunks = [selected[i:i+chunk_size] for i in range(0, len(selected), chunk_size)]
    chunk_summaries = [summarize_chunk(chunk, group_name) for chunk in chunks]

    # Reduce : meta-resume
    final_summary = meta_summarize(chunk_summaries, group_name, len(verbatims))
    return final_summary
```

**Donnees d'entree** :
- `analyse_formatteddata.value_text` via `analyse_semanticgroup_validated_formatted_data`
- Informations du groupe (`analyse_semanticgroup.name`)
- Optionnellement, les tonalites (R2) pour stratifier l'echantillonnage

**Sortie attendue** :
```json
{
  "group_id": 640,
  "group_name": "Le manque de moyens humains et financiers",
  "total_verbatims": 2534,
  "summary": "La grande majorite des contributions exprime une inquietude profonde face au manque de moyens humains dans les etablissements de sante. Les participants citent recurrament le sous-effectif infirmier...",
  "key_formulations": [
    "manque de personnel",
    "a bout de souffle",
    "conditions indignes"
  ],
  "dominant_register": "revendicatif (68%), temoignage_vecu (22%)"
}
```

**Effort** : MOYEN a ELEVE -- l'architecture map-reduce demande du soin, et le cout API peut etre significatif pour 90k verbatims (estimer ~100-200 USD pour une thematique complete avec Sonnet).

**Gain** : TRES ELEVE -- automatise la redaction des blocs 2 et 3. L'analyste passe de "lire des milliers de verbatims" a "relire et ajuster une synthese pre-ecrite".

---

### R8. Embeddings francais dedies et stockage vectoriel

**Technique** : Remplacer ou completer les embeddings ada-002 (anglais-centric) par des embeddings multilingues/francais plus performants, stockes dans pgvector pour des recherches de similarite natives en SQL.

**Blocs cibles** : Tous (fondation technique pour R1, R4, R5)

**Implementation** :
```python
# Stack : sentence-transformers, pgvector (extension PostgreSQL)

# Modeles recommandes pour le francais (par ordre de pertinence) :
# 1. intfloat/multilingual-e5-large (1024 dim) -- excellent multilingue
# 2. dangvantuan/sentence-camembert-large (1024 dim) -- specifique francais
# 3. OrdalieTech/Solon-embeddings-large-0.1 (1024 dim) -- francais optimise

from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("intfloat/multilingual-e5-large")

# Encoder avec prefixe (requis pour e5)
def encode_verbatims(texts: list[str]) -> np.ndarray:
    prefixed = [f"query: {t}" for t in texts]
    return model.encode(prefixed, batch_size=64, show_progress_bar=True,
                        normalize_embeddings=True)

# --- Installation pgvector ---
# CREATE EXTENSION IF NOT EXISTS vector;
#
# ALTER TABLE analyse_formatteddataembeddings
#   ADD COLUMN embedding_e5 vector(1024);
#
# CREATE INDEX idx_embedding_e5_ivfflat
#   ON analyse_formatteddataembeddings
#   USING ivfflat (embedding_e5 vector_cosine_ops)
#   WITH (lists = 100);

# --- Recherche de similarite native en SQL ---
# SELECT fd.value_text,
#        fde.embedding_e5 <=> query_embedding::vector AS distance
# FROM analyse_formatteddataembeddings fde
# JOIN analyse_formatteddata fd ON fd.value_text = fde.text
# ORDER BY distance
# LIMIT 10;
```

**Donnees d'entree** :
- `analyse_formatteddata.value_text`
- Table `analyse_formatteddataembeddings` a enrichir

**Sortie** : Colonne `vector(1024)` dans `analyse_formatteddataembeddings` + index IVFFlat pour recherche rapide.

**Effort** : MOYEN -- encodage de ~345k textes (~2-4h sur GPU, ~8-12h sur CPU), installation pgvector.

**Gain** : MOYEN a ELEVE -- ameliore la qualite de toutes les analyses basees sur les embeddings (R1, R4, R5). Les embeddings francais captent mieux les nuances linguistiques que ada-002.

---

### R9. Pipeline automatise de generation de fiches

**Technique** : Orchestrer l'ensemble des recommandations R1-R8 dans un pipeline automatise qui, pour une thematique donnee, produit un brouillon complet de fiche.

**Blocs cibles** : Tous les blocs (2 a 9)

**Implementation** :
```python
# Stack : prefect ou dagster (orchestration), jinja2 (templates),
#         toutes les librairies precedentes

# Architecture du pipeline
#
# [Input: semantic_analysis_id + thematique]
#     |
#     v
# [Etape 1] Extraction SQL des verbatims + segments  (R3)
#     |
#     v
# [Etape 2] Classification tonalite (batch LLM)       (R2)
#     |
#     v
# [Etape 3] BERTopic / affinage sous-themes            (R5)
#     |
#     v
# [Etape 4] Selection representative + outliers         (R1)
#     |
#     v
# [Etape 5] Cross-segment analysis                      (R3)
#     |
#     v
# [Etape 6] Consensus/Dissensus scoring                 (R4)
#     |
#     v
# [Etape 7] NER + extraction propositions               (R6)
#     |
#     v
# [Etape 8] Summarization hierarchique                  (R7)
#     |
#     v
# [Etape 9] Generation du brouillon de fiche (template)
#     |
#     v
# [Output: fiche_brouillon.docx / .md]

from dataclasses import dataclass
from typing import Optional

@dataclass
class FicheThematique:
    thematique: str
    analysis_id: int

    # Bloc 2
    volume_total: int
    rang_thematique: int
    distribution_tonalite: dict
    formulations_dominantes: list[str]
    summary_transverse: str

    # Bloc 3
    enjeux_majeurs: list[dict]  # top 3-5 avec resume, volume, rang

    # Bloc 4
    consensus: list[dict]  # themes convergents avec score et narrative

    # Bloc 5
    dissensus: list[dict]  # themes divergents avec tensions identifiees

    # Bloc 6
    focus_citoyens: dict   # specificites citoyens
    focus_pros: dict       # specificites professionnels
    comparaison: list[dict]  # themes avec surrepresentation significative

    # Blocs 7/9
    verbatims_representatifs: list[dict]  # par enjeu, avec distance au centroide

    # Bloc 8
    propositions: list[dict]  # classees par categorie, avec acteurs et niveau

def generate_fiche(analysis_id: int) -> FicheThematique:
    """Pipeline complet de generation d'une fiche thematique."""
    # ... orchestration des etapes R1-R8
    pass

# Template Jinja2 pour la mise en forme
FICHE_TEMPLATE = """
# {{ fiche.thematique }}

## Bloc 2 -- Analyse transverse
- Volume : {{ fiche.volume_total }} verbatims (rang {{ fiche.rang_thematique }}/12)
- Tonalite dominante : {{ fiche.distribution_tonalite | format_tonality }}
- Formulations recurrentes : {{ fiche.formulations_dominantes | join(', ') }}

{{ fiche.summary_transverse }}

## Bloc 3 -- Enjeux majeurs
{% for enjeu in fiche.enjeux_majeurs %}
### {{ loop.index }}. {{ enjeu.name }} ({{ enjeu.count }} contributions)
{{ enjeu.summary }}
{% endfor %}

...
"""
```

**Effort** : ELEVE -- integration de tous les composants, tests, UI de validation pour l'analyste.

**Gain** : TRANSFORMATIONNEL -- passe d'un processus de production de fiches en jours/semaines a heures. L'analyste humain valide et ajuste plutot que rediger from scratch.

---

## Tableau recapitulatif

| # | Recommandation | Blocs | Effort | Gain | Pre-requis | Cout API estime |
|---|---------------|-------|--------|------|------------|-----------------|
| R1 | Selection intelligente (centroide) | 7, 9 | FAIBLE | ELEVE | Aucun (embeddings existants) | 0 EUR |
| R2 | Classification tonalite (LLM) | 2, 4, 5 | FAIBLE-MOYEN | ELEVE | Aucun | ~15-25 EUR/thematique |
| R3 | Cross-segment chi2 + divergence | 6 | FAIBLE | ELEVE | Aucun | 0 EUR |
| R4 | Consensus/Dissensus multi-signaux | 4, 5 | MOYEN | TRES ELEVE | R2, R3 | ~10-15 EUR/thematique |
| R5 | BERTopic sous-themes | 2, 3 | MOYEN | ELEVE | Aucun (ada-002) | 0 EUR (local) |
| R6 | NER + extraction propositions | 3, 8 | MOYEN | ELEVE | Aucun | ~20-30 EUR/thematique |
| R7 | Summarization hierarchique | 2, 3 | MOYEN-ELEVE | TRES ELEVE | R1 (selection) | ~100-200 EUR/thematique |
| R8 | Embeddings francais + pgvector | Tous | MOYEN | MOYEN-ELEVE | Infra | 0 EUR (local) |
| R9 | Pipeline automatise complet | Tous | ELEVE | TRANSFORMATIONNEL | R1-R8 | Variable |

---

## Plan d'implementation recommande

### Phase 1 : Semaine 1-2 (Quick wins)
1. **R1** -- Selection intelligente : immediate, les embeddings ada-002 existent pour 345k verbatims.
2. **R3** -- Cross-segment : purement statistique, requiert seulement du SQL et scipy.
3. **R2** -- Tonalite : commencer par un echantillon de 1000 verbatims pour calibrer le prompt, puis batch.

### Phase 2 : Semaine 3-5 (Structuration)
4. **R5** -- BERTopic : exploiter les embeddings existants, comparer avec les groupes semantiques.
5. **R4** -- Consensus/Dissensus : integrer les signaux de R2, R3 et les embeddings.
6. **R6** -- NER + propositions : deployer CamemBERT-NER + batch LLM.

### Phase 3 : Semaine 6-10 (Profondeur)
7. **R7** -- Summarization : pipeline map-reduce sur les thematiques prioritaires.
8. **R8** -- Embeddings francais : migration vers e5-large + pgvector si les resultats ada-002 sont insuffisants.
9. **R9** -- Pipeline : integration et template de fiche automatisee.

---

## Notes techniques complementaires

### Gestion des couts API
- **Claude Sonnet** est recommande pour R2, R6, R7 (bon rapport qualite/prix pour la classification et la synthese).
- **Claude Haiku** peut suffire pour R2 (classification simple) a 1/10e du cout.
- Le **batching** (20-50 verbatims par appel) reduit les couts de 80-90% par rapport a un appel par verbatim.
- Pour R7, l'echantillonnage stratifie (500 verbatims par groupe au lieu de tous) reduit les couts sans perte significative de qualite.

### Reproducibilite
- Chaque modele/prompt doit etre versionne (stocker le hash du prompt dans la table de resultats).
- Les embeddings doivent etre regeneres si le modele change (colonne `model_version` dans les tables de sortie).
- Les seuils (consensus > 0.7, etc.) doivent etre calibres sur un echantillon annote par les analystes.

### Performance
- 345k embeddings ada-002 x 1536 dim = ~2 GB en memoire. Faisable sur une machine avec 8+ GB RAM.
- BERTopic avec UMAP/HDBSCAN sur 25k verbatims : ~5-10 min sur CPU.
- CamemBERT-NER : ~1000 verbatims/min sur CPU, ~10k/min sur GPU.

### Jointure embeddings <-> formatteddata
- Attention : la table `analyse_formatteddataembeddings` est liee a `analyse_formatteddata` par le champ `text` (pas par `id`). Il faudra idealement creer un index ou une colonne `formatteddata_id` pour optimiser les jointures :
```sql
ALTER TABLE analyse_formatteddataembeddings ADD COLUMN formatteddata_id BIGINT;
UPDATE analyse_formatteddataembeddings fde
SET formatteddata_id = fd.id
FROM analyse_formatteddata fd
WHERE fd.value_text = fde.text;
CREATE INDEX idx_fde_fdid ON analyse_formatteddataembeddings(formatteddata_id);
```
