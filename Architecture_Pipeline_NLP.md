# Architecture du Pipeline ML/NLP d'Analyse de Verbatims pour Fiches Thematiques

> **Document d'architecture technique** -- Version 1.0
> Projet : Industrialisation des fiches thematiques -- Etats Generaux de la Sante et de la Protection Sociale
> Date : 2026-02-11

---

## Table des matieres

1. [Vue d'ensemble](#1-vue-densemble)
2. [Diagramme d'architecture global](#2-diagramme-darchitecture-global)
3. [Description detaillee de chaque etape](#3-description-detaillee-de-chaque-etape)
4. [Schema des artefacts produits](#4-schema-des-artefacts-produits)
5. [Correspondance artefacts / blocs de la fiche](#5-correspondance-artefacts--blocs-de-la-fiche)
6. [Strategie de deploiement en 3 phases](#6-strategie-de-deploiement-en-3-phases)
7. [Estimation de l'effort](#7-estimation-de-leffort)
8. [Decisions d'architecture (ADR)](#8-decisions-darchitecture-adr)
9. [Annexes](#9-annexes)

---

## 1. Vue d'ensemble

### 1.1 Probleme resolu

Le processus actuel de production d'une fiche thematique est semi-manuel :

```
themes_enriched_mapping.json  -->  Requetes SQL manuelles  -->  Lecture humaine  -->  Redaction
       (mapping theme)             (via MCP pg-mt)            (~5-25K verbatims)    (Claude + humain)
```

Ce processus requiert 4 a 8 heures par fiche, avec une forte dependance a l'expertise de l'analyste pour selectionner les verbatims pertinents, identifier les consensus/dissensus, et structurer les enjeux.

### 1.2 Solution proposee

Un pipeline Python parametrable qui prend en entree une cle thematique (ex: `3_acces_soins`) et produit un ensemble d'artefacts JSON structures, directement exploitables par un LLM ou un humain pour rediger les 9 blocs de la fiche.

### 1.3 Principes directeurs

- **Reproductibilite** : memes entrees = memes artefacts (hors appels LLM, qui sont caches)
- **Tracabilite** : chaque artefact reference ses sources (analysis_id, context_id, verbatim_id)
- **Incremental** : chaque etape peut etre relancee independamment
- **Laptop-friendly** : pas de GPU requis en phase 1-2, modeles legers + API Claude
- **Parametre par thematique** : un seul point d'entree, une seule cle

---

## 2. Diagramme d'architecture global

### 2.1 Pipeline principal

```mermaid
flowchart TD
    subgraph ENTREE["ENTREE"]
        TK["Cle thematique<br/>(ex: 3_acces_soins)"]
        CFG["Config pipeline<br/>pipeline_config.yaml"]
    end

    subgraph SOURCES["SOURCES DE DONNEES"]
        PG[(PostgreSQL<br/>pg-mt)]
        REF["referentiel_mutualite.json"]
        MAP["themes_enriched_mapping.json"]
    end

    subgraph ETAPE1["ETAPE 1 -- EXTRACTION"]
        E1A["1a. Resolution thematique<br/>theme --> questions --> context_ids --> analysis_ids"]
        E1B["1b. Extraction verbatims<br/>SQL via psycopg2"]
        E1C["1c. Extraction referentiel<br/>groupes semantiques + mots-cles"]
        E1D["1d. Extraction segmentation<br/>profils participants"]
    end

    subgraph ETAPE2["ETAPE 2 -- STATISTIQUES & VOLUMETRIE"]
        E2A["2a. Comptages<br/>volumes par question, analyse, cluster"]
        E2B["2b. Rang thematique<br/>comparaison inter-themes"]
        E2C["2c. Repartition par public<br/>citoyens vs professionnels"]
        E2D["2d. Formulations dominantes<br/>TF-IDF + frequences mots-cles"]
    end

    subgraph ETAPE3["ETAPE 3 -- ANALYSE SEMANTIQUE"]
        E3A["3a. Classification tonalite<br/>CamemBERT sentiment"]
        E3B["3b. Detection enjeux majeurs<br/>top-K clusters ponderes"]
        E3C["3c. Embedding verbatims<br/>sentence-transformers"]
    end

    subgraph ETAPE4["ETAPE 4 -- CONSENSUS / DISSENSUS"]
        E4A["4a. Detection consensus<br/>clusters convergents cit. + pros"]
        E4B["4b. Detection dissensus<br/>clusters opposes / tensions"]
        E4C["4c. Scoring confiance<br/>volume + coherence + accord"]
    end

    subgraph ETAPE5["ETAPE 5 -- SELECTION VERBATIMS"]
        E5A["5a. Verbatims representatifs<br/>MMR diversite + centralite"]
        E5B["5b. Verbatims solutions<br/>filtrage intentions propositions"]
        E5C["5c. Focus par public<br/>segmentation cit. / pros"]
    end

    subgraph ETAPE6["ETAPE 6 -- ENRICHISSEMENT LLM"]
        E6A["6a. Definition thematique<br/>Claude API + web search"]
        E6B["6b. Encadre statistique<br/>Claude API + sources web"]
        E6C["6c. Synthese enjeux<br/>Claude API sur clusters"]
        E6D["6d. Redaction pistes solutions<br/>Claude API sur verbatims filtres"]
    end

    subgraph SORTIE["ARTEFACTS DE SORTIE"]
        A1["01_extraction.json"]
        A2["02_statistiques.json"]
        A3["03_analyse_semantique.json"]
        A4["04_consensus_dissensus.json"]
        A5["05_verbatims_selectionnes.json"]
        A6["06_enrichissement_llm.json"]
        AM["MANIFEST.json<br/>(metadonnees pipeline)"]
    end

    TK --> E1A
    CFG --> E1A
    MAP --> E1A
    E1A --> E1B
    E1A --> E1C
    E1A --> E1D
    PG --> E1B
    PG --> E1D
    REF --> E1C

    E1B --> A1
    E1C --> A1
    E1D --> A1

    A1 --> E2A
    A1 --> E2B
    A1 --> E2C
    A1 --> E2D

    E2A --> A2
    E2B --> A2
    E2C --> A2
    E2D --> A2

    A1 --> E3A
    A1 --> E3B
    A1 --> E3C

    E3A --> A3
    E3B --> A3
    E3C --> A3

    A1 --> E4A
    A1 --> E4B
    A3 --> E4A
    A3 --> E4B
    E4A --> E4C
    E4B --> E4C

    E4A --> A4
    E4B --> A4
    E4C --> A4

    A1 --> E5A
    A3 --> E5A
    A1 --> E5B
    A1 --> E5C

    E5A --> A5
    E5B --> A5
    E5C --> A5

    A2 --> E6A
    A2 --> E6B
    A3 --> E6C
    A5 --> E6D

    E6A --> A6
    E6B --> A6
    E6C --> A6
    E6D --> A6

    A1 --> AM
    A2 --> AM
    A3 --> AM
    A4 --> AM
    A5 --> AM
    A6 --> AM
```

### 2.2 Arborescence des fichiers de sortie

```mermaid
flowchart LR
    subgraph OUTPUT["output/3_acces_soins/2026-02-11_143022/"]
        direction TB
        M["MANIFEST.json"]
        D1["01_extraction.json"]
        D2["02_statistiques.json"]
        D3["03_analyse_semantique.json"]
        D4["04_consensus_dissensus.json"]
        D5["05_verbatims_selectionnes.json"]
        D6["06_enrichissement_llm.json"]
        CACHE["cache/<br/>embeddings_3_acces_soins.npy<br/>sentiment_cache.json"]
        LOGS["logs/<br/>pipeline.log"]
    end
```

### 2.3 Flux de donnees par bloc de la fiche

```mermaid
flowchart LR
    subgraph BLOCS["9 BLOCS DE LA FICHE"]
        B1["BLOC 1<br/>Definition"]
        B2["BLOC 2<br/>Analyse transverse"]
        B3["BLOC 3<br/>Enjeux majeurs"]
        B4["BLOC 4<br/>Consensus"]
        B4bis["BLOC 4bis<br/>Encadre stats"]
        B5["BLOC 5<br/>Dissensus"]
        B6["BLOC 6<br/>Focus publics"]
        B7["BLOC 7<br/>Verbatims representatifs"]
        B8["BLOC 8<br/>Pistes solution"]
        B9["BLOC 9<br/>Verbatims solutions"]
    end

    A6_def["06: definition"] --> B1
    A2_vol["02: volumes, rang, tonalite"] --> B2
    A2_form["02: formulations"] --> B2
    A3_sent["03: tonalite sentiment"] --> B2
    A3_enj["03: enjeux ponderes"] --> B3
    A4_cons["04: consensus"] --> B4
    A6_stat["06: encadre stats"] --> B4bis
    A4_diss["04: dissensus"] --> B5
    A5_pub["05: focus publics"] --> B6
    A5_rep["05: verbatims representatifs"] --> B7
    A6_sol["06: pistes solutions"] --> B8
    A5_vsol["05: verbatims solutions"] --> B9
```

---

## 3. Description detaillee de chaque etape

---

### ETAPE 1 -- Extraction et resolution thematique

**Objectif** : A partir de la cle thematique, resoudre toutes les references (questions, context_ids, analysis_ids) et extraire les donnees brutes de PostgreSQL et du referentiel JSON.

#### 1a. Resolution thematique

| Champ | Valeur |
|---|---|
| **Input** | Cle thematique (ex: `3_acces_soins`), `themes_enriched_mapping.json` |
| **Output** | Structure resolue : questions, context_ids, analysis_ids, public (citoyens/pros) |
| **Technique** | Lookup JSON deterministe |
| **Librairie** | `json` (stdlib) |
| **Complexite** | O(1) |

**Schema de sortie** :
```json
{
  "theme_key": "3_acces_soins",
  "theme_name": "Acces aux soins et accompagnement a tous les ages de la vie",
  "resolved": {
    "questions": [
      {
        "q_num": 14,
        "text": "Ou vous vous etes senti pleinement soutenu...",
        "public": "citoyens",
        "context_ids": [361],
        "analysis_ids": [341]
      }
    ],
    "all_context_ids": [361, 362, 396, 397, 439, 440],
    "all_analysis_ids": [341, 342, 420, 437, 439],
    "questions_citoyens": ["..."],
    "questions_professionnels": ["..."]
  }
}
```

#### 1b. Extraction des verbatims

| Champ | Valeur |
|---|---|
| **Input** | Liste de context_ids resolus |
| **Output** | Verbatims bruts avec metadonnees (id, texte, context_id, participant_id) |
| **Technique** | Requete SQL parametree |
| **Librairie** | `psycopg2` ou `sqlalchemy` |
| **Volume** | 5 000 a 25 000 verbatims par thematique |

**Requete SQL principale** :
```sql
SELECT fd.id, fd.value_text, fd.context_id, fd.participant_id
FROM analyse_formatteddata fd
WHERE fd.context_id IN (%s)
  AND fd.value_text IS NOT NULL
  AND fd.value_text != ''
ORDER BY fd.context_id, fd.id;
```

**Schema de sortie** :
```json
{
  "verbatims": [
    {
      "id": 123456,
      "value_text": "texte du verbatim...",
      "context_id": 362,
      "participant_id": 78901,
      "char_length": 142
    }
  ],
  "count_by_context": {
    "361": 8234,
    "362": 9876
  },
  "total_count": 24506
}
```

#### 1c. Extraction du referentiel semantique

| Champ | Valeur |
|---|---|
| **Input** | Liste de analysis_ids, `referentiel_mutualite.json` |
| **Output** | Arbre des groupes semantiques avec comptages et mots-cles |
| **Technique** | Parsing JSON + reconstruction arbre hierarchique |
| **Librairie** | `json` (stdlib) |

**Schema de sortie** :
```json
{
  "analyses": [
    {
      "analysis_id": 342,
      "titre": "Ou avez-vous rencontre des difficultes ?",
      "nombre_verbatims_valides": 22590,
      "groupes_racine": [
        {
          "id": 1234,
          "titre": "Dans l'acces aux soins et a de l'accompagnement",
          "verbatims_valides_recursif": 16480,
          "mots_cles": ["specialiste", "generaliste", "medecin", "attente"],
          "children": [
            {
              "id": 1235,
              "titre": "Difficulte a trouver un specialiste",
              "verbatims_valides_recursif": 3381,
              "mots_cles": ["dermatologue", "ophtalmologue", "gyneco"]
            }
          ]
        }
      ]
    }
  ]
}
```

#### 1d. Extraction des donnees de segmentation

| Champ | Valeur |
|---|---|
| **Input** | Liste de participant_ids (extraits de 1b) |
| **Output** | Profils demographiques : public (citoyen/pro), age, genre, region |
| **Technique** | Requete SQL avec JOIN sur tables de segmentation |
| **Librairie** | `psycopg2` |

**Requete SQL** :
```sql
SELECT pp.participant_id, s.primary_name, sc.name as category
FROM analyse_participantprofile pp
JOIN analyse_participantprofile_segmentations pps
  ON pps.participantprofile_id = pp.id
JOIN analyse_segmentation s ON pps.segmentation_id = s.id
JOIN analyse_segmentationcategory sc ON s.category_id = sc.id
WHERE pp.participant_id IN (%s);
```

**Schema de sortie** :
```json
{
  "participants": {
    "78901": {
      "segments": {
        "public": "citoyen",
        "age": "35-49",
        "region": "Ile-de-France"
      }
    }
  },
  "distribution": {
    "public": {"citoyens": 18234, "professionnels": 6272},
    "age": {"18-24": 1023, "25-34": 3456, "35-49": 8765, "50-64": 7234, "65+": 4028}
  }
}
```

---

### ETAPE 2 -- Statistiques et volumetrie

**Objectif** : Calculer tous les indicateurs quantitatifs pour alimenter le Bloc 2 (analyse transverse) et le Bloc 4bis (encadre statistique).

#### 2a. Comptages et volumes

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` |
| **Output** | Volumes par question, par analyse, par cluster (niveaux 1 et 2) |
| **Technique** | Aggregation Python |
| **Librairie** | `pandas` |

**Schema de sortie** :
```json
{
  "volume_total": 87645,
  "volume_par_analyse": {
    "341": {"titre": "Soutenu pleinement", "count": 21596},
    "342": {"titre": "Difficultes rencontrees", "count": 22590},
    "437": {"titre": "Vos idees", "count": 18916},
    "439": {"titre": "Voeux generations futures", "count": 24506}
  },
  "volume_par_question": {
    "14": 8234,
    "16": 9876,
    "46": 12453,
    "47": 10876,
    "84": 6463,
    "85": 4143
  },
  "top_clusters_niveau1": [
    {
      "cluster": "Dans l'acces aux soins et a de l'accompagnement",
      "analysis_id": 342,
      "count": 16480,
      "percentage": 18.8
    }
  ]
}
```

#### 2b. Rang thematique

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` + volumes de toutes les thematiques (pre-calcules ou calcules a la volee) |
| **Output** | Classement de la thematique parmi les 12 themes |
| **Technique** | Tri par volume |
| **Librairie** | `pandas` |

**Strategie** : Pour obtenir le rang, le pipeline doit connaitre le volume total des 12 thematiques. Deux options :
- **Option A** (recommandee phase 1) : Pre-calculer les volumes de toutes les thematiques dans un fichier `volumes_thematiques.json` mis a jour periodiquement.
- **Option B** (phase 3) : Calculer a la volee en interrogeant la base pour chaque thematique.

**Schema de sortie** :
```json
{
  "rang": 2,
  "sur": 12,
  "volume_theme": 87645,
  "classement": [
    {"theme": "9_financement", "volume": 88125, "rang": 1},
    {"theme": "3_acces_soins", "volume": 87645, "rang": 2},
    {"theme": "1_prevention", "volume": 75815, "rang": 3}
  ]
}
```

#### 2c. Repartition par public

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` (verbatims + segmentation) |
| **Output** | Repartition citoyens / professionnels avec volumes par question |
| **Technique** | Croisement verbatims x segmentation |
| **Librairie** | `pandas` |

**Schema de sortie** :
```json
{
  "repartition_globale": {
    "citoyens": {"count": 65234, "percentage": 74.4},
    "professionnels": {"count": 22411, "percentage": 25.6}
  },
  "par_question": {
    "14": {"citoyens": 8234, "professionnels": 0},
    "84": {"citoyens": 0, "professionnels": 6463}
  }
}
```

#### 2d. Formulations dominantes

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` (verbatims + mots-cles referentiel) |
| **Output** | Top mots-cles, n-grams, termes TF-IDF |
| **Technique** | TF-IDF sur corpus de verbatims + frequence mots-cles du referentiel |
| **Librairie** | `scikit-learn` (TfidfVectorizer), `spacy` (tokenisation fr) |

**Methode** :
1. Tokeniser les verbatims avec `spacy` (modele `fr_core_news_sm`)
2. Supprimer les stopwords francais
3. Calculer TF-IDF sur les unigrammes et bigrammes
4. Croiser avec les mots-cles du referentiel (`analyse_semantickeyword`)
5. Produire un classement fusionne

**Schema de sortie** :
```json
{
  "mots_cles_referentiel_top20": [
    {"mot": "soins", "frequence_clusters": 34, "score": 0.92},
    {"mot": "medecin", "frequence_clusters": 28, "score": 0.87}
  ],
  "tfidf_top30": [
    {"terme": "medecin traitant", "score_tfidf": 0.045},
    {"terme": "desert medical", "score_tfidf": 0.038}
  ],
  "bigrams_top20": [
    {"bigram": "acces soins", "count": 4523},
    {"bigram": "prise charge", "count": 3876}
  ]
}
```

---

### ETAPE 3 -- Analyse semantique

**Objectif** : Enrichir les donnees avec une analyse de tonalite (sentiment), identifier les enjeux majeurs ponderes, et calculer des embeddings pour la selection de verbatims.

#### 3a. Classification de tonalite (sentiment analysis)

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` (verbatims) |
| **Output** | Score de sentiment par verbatim, distribution globale |
| **Technique** | Classification de sentiment avec modele pre-entraine francais |
| **Librairie** | `transformers` (HuggingFace), modele `tblard/tf-allocine` ou `cmarkea/distilcamembert-base-sentiment` |
| **Contrainte** | CPU : ~2-5 verbatims/sec avec distilcamembert, soit ~1.5h pour 25K. Possibilite de batch et cache. |

**Methode** :
1. Charger le modele `cmarkea/distilcamembert-base-sentiment` (165MB, CPU-friendly)
2. Truncation a 512 tokens par verbatim
3. Prediction : positif / neutre / negatif + score de confiance
4. Caching des resultats dans `cache/sentiment_cache.json`

**Schema de sortie** :
```json
{
  "distribution_globale": {
    "positif": {"count": 28456, "percentage": 32.5},
    "neutre": {"count": 34210, "percentage": 39.0},
    "negatif": {"count": 24979, "percentage": 28.5}
  },
  "distribution_par_analyse": {
    "341": {"positif": 65.2, "neutre": 25.1, "negatif": 9.7},
    "342": {"positif": 8.3, "neutre": 22.4, "negatif": 69.3}
  },
  "tonalite_dominante": "contrastee",
  "verbatims_sentiments": {
    "123456": {"label": "negatif", "score": 0.94},
    "123457": {"label": "positif", "score": 0.87}
  }
}
```

#### 3b. Detection des enjeux majeurs

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` (referentiel semantique), `02_statistiques.json` (comptages) |
| **Output** | Top 3-5 enjeux classes par score pondere |
| **Technique** | Score composite = volume x diversite questions x profondeur semantique |
| **Librairie** | `numpy`, `pandas` |

**Methode de ponderation** :
```
score_enjeu = (
    0.5 * normalise(verbatims_valides_recursif)     # volume brut
  + 0.2 * normalise(nb_questions_source)             # transversalite
  + 0.2 * normalise(nb_sous_clusters)                # richesse semantique
  + 0.1 * normalise(profondeur_arbre)                # structuration
)
```

**Schema de sortie** :
```json
{
  "enjeux_top5": [
    {
      "rang": 1,
      "titre": "L'acces aux medecins et specialistes : la penurie au quotidien",
      "score": 0.94,
      "volume": 16480,
      "analysis_id": 342,
      "cluster_ids": [1234, 1235, 1236],
      "description_clusters": ["Difficulte a trouver un specialiste", "..."],
      "questions_sources": [16],
      "verbatims_sample_ids": [123456, 123457, 123458]
    }
  ]
}
```

#### 3c. Calcul d'embeddings

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` (verbatims) |
| **Output** | Matrice d'embeddings (numpy array) + index verbatim_id |
| **Technique** | Sentence embeddings multilingues |
| **Librairie** | `sentence-transformers`, modele `paraphrase-multilingual-MiniLM-L12-v2` (420MB) |
| **Contrainte** | CPU : ~100-200 verbatims/sec avec MiniLM, soit ~2-4 min pour 25K. Cache en .npy |

**Methode** :
1. Charger le modele sentence-transformers multilingual
2. Encoder tous les verbatims en vecteurs de dimension 384
3. Sauvegarder dans `cache/embeddings_{theme_key}.npy`
4. Sauvegarder l'index `cache/embeddings_index_{theme_key}.json`

**Note** : Les embeddings de la table `analyse_formatteddataembeddings` (284K embeddings deja calcules) seront utilises en priorite si disponibles (phase 2). En phase 1, on recalcule avec sentence-transformers pour garantir l'homogeneite.

**Schema de sortie** :
```json
{
  "model": "paraphrase-multilingual-MiniLM-L12-v2",
  "dimension": 384,
  "count": 24506,
  "cache_file": "cache/embeddings_3_acces_soins.npy",
  "index_file": "cache/embeddings_index_3_acces_soins.json"
}
```

---

### ETAPE 4 -- Detection consensus et dissensus

**Objectif** : Identifier automatiquement les zones d'accord (consensus) et de desaccord (dissensus) entre citoyens et professionnels, et au sein de chaque public.

#### 4a. Detection des consensus

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` (referentiel), `03_analyse_semantique.json` (tonalite) |
| **Output** | Clusters convergents entre citoyens et professionnels |
| **Technique** | Appariement semantique inter-analyses + validation volumetrique |
| **Librairie** | `sentence-transformers` (similarite titres clusters), `numpy` |

**Methode** :
1. **Appariement par titres de clusters** : Calculer la similarite cosinus entre les titres des clusters citoyens et professionnels. Seuil >= 0.75 pour considerer un appariement.
2. **Validation volumetrique** : Un consensus est fort si le cluster est present dans au moins 2 questions differentes ET depasse 500 verbatims cumules.
3. **Absence de contre-cluster** : Verifier qu'il n'existe pas de cluster semantiquement oppose de taille > 20% du cluster consensus.
4. **Score de consensus** :

```
score_consensus = (
    0.4 * normalise(volume_cumule)
  + 0.3 * similarite_cosinus_titres
  + 0.2 * normalise(nb_questions_couvertes)
  + 0.1 * (1 - ratio_contre_cluster)
)
```

**Schema de sortie** :
```json
{
  "consensus": [
    {
      "rang": 1,
      "titre_synthetique": "Le medecin traitant comme pilier du parcours de soins",
      "score": 0.91,
      "clusters_citoyens": [
        {"id": 1500, "titre": "Soutien du medecin traitant", "volume": 4112}
      ],
      "clusters_professionnels": [
        {"id": 1600, "titre": "Renforcer le role du generaliste", "volume": 431}
      ],
      "volume_cumule": 4543,
      "nb_questions": 3,
      "evidence_verbatim_ids": [123456, 234567, 345678]
    }
  ]
}
```

#### 4b. Detection des dissensus

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json` (referentiel), `03_analyse_semantique.json` |
| **Output** | Tensions et points de desaccord identifies |
| **Technique** | Detection de paires oppositionnelles + analyse de polarisation |
| **Librairie** | `sentence-transformers`, `numpy`, `scikit-learn` |

**Methode** :
1. **Detection lexicale d'opposition** : Rechercher des marqueurs d'opposition dans les titres de clusters : "vs", "contre", "supprimer/maintenir", "obliger/liberte", paires antonymiques.
2. **Analyse de sentiment croise** : Quand deux clusters traitent du meme sujet mais avec des sentiments opposes (un positif, un negatif), signaler un dissensus.
3. **Detection de sujets controverses** : Clusters ou la variance interne de sentiment est elevee (> 0.6 sur une echelle 0-1).
4. **Heuristiques specifiques au corpus** :
   - Clusters contenant "supprimer", "obliger", "contraindre" : candidats dissensus
   - Clusters avec ratio citoyens/pros tres desequilibre (>10:1 ou <1:10) sur le meme sujet

**Schema de sortie** :
```json
{
  "dissensus": [
    {
      "rang": 1,
      "titre_synthetique": "Contrainte a l'installation vs. liberte professionnelle",
      "type": "opposition_citoyens_pros",
      "score_tension": 0.85,
      "pole_1": {
        "position": "Contraindre l'installation des medecins",
        "clusters": [{"id": 1700, "titre": "...", "volume": 828}],
        "public_dominant": "citoyens"
      },
      "pole_2": {
        "position": "Preserver la liberte d'installation",
        "clusters": [{"id": 1800, "titre": "...", "volume": 312}],
        "public_dominant": "professionnels"
      },
      "evidence_verbatim_ids": [456789, 567890]
    }
  ]
}
```

#### 4c. Scoring de confiance

| Champ | Valeur |
|---|---|
| **Input** | Resultats de 4a et 4b |
| **Output** | Score de confiance pour chaque consensus/dissensus identifie |
| **Technique** | Meta-scoring multifactoriel |
| **Librairie** | `numpy` |

Chaque consensus/dissensus recoit un tag de fiabilite :
- **FORT** (score >= 0.8) : Fort volume, appariement semantique clair, multi-questions
- **MODERE** (0.5 <= score < 0.8) : Volume significatif, appariement partiel
- **FAIBLE** (score < 0.5) : Signal emergeant, a verifier manuellement

---

### ETAPE 5 -- Selection de verbatims

**Objectif** : Selectionner les verbatims les plus representatifs pour les Blocs 7 (verbatims representatifs) et 9 (verbatims solutions), et le materiau pour le Bloc 6 (focus publics).

#### 5a. Verbatims representatifs (Bloc 7)

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json`, `03_analyse_semantique.json` (embeddings, sentiment) |
| **Output** | 6-10 verbatims representatifs (3-5 citoyens, 3-5 pros) |
| **Technique** | Maximal Marginal Relevance (MMR) : diversite + centralite |
| **Librairie** | `numpy`, `scikit-learn` |

**Methode MMR** :
1. Pour chaque cluster majeur (top 5 enjeux), calculer le centroide des embeddings.
2. Selectionner le verbatim le plus proche du centroide (representativite).
3. Appliquer MMR : penaliser les verbatims trop similaires aux deja selectionnes (diversite).
4. Filtrer : longueur entre 50 et 500 caracteres, score sentiment > 0.6, pas de doublons semantiques.

```
MMR(v) = lambda * sim(v, centroide) - (1 - lambda) * max(sim(v, v_deja_selectionne))
lambda = 0.6 (favorise legerement la representativite)
```

**Criteres de qualite d'un verbatim representatif** :
- Longueur : 50-500 caracteres (ni trop court ni trop long)
- Articule clairement une idee ou un temoignage
- Representatif du cluster dont il est issu (proximite au centroide)
- Diversifie par rapport aux autres verbatims selectionnes (MMR)
- Diversifie par public (citoyens et pros)

**Schema de sortie** :
```json
{
  "verbatims_representatifs": {
    "citoyens": [
      {
        "id": 123456,
        "text": "Je vis dans un desert medical...",
        "context_id": 362,
        "cluster_source": "Difficulte a trouver un generaliste",
        "analysis_id": 342,
        "mmr_score": 0.87,
        "sentiment": "negatif",
        "char_length": 245
      }
    ],
    "professionnels": [
      {
        "id": 234567,
        "text": "Remettre le soin au centre...",
        "context_id": 439,
        "cluster_source": "Recentrer sur le patient",
        "analysis_id": 437,
        "mmr_score": 0.82,
        "sentiment": "constructif",
        "char_length": 178
      }
    ]
  }
}
```

#### 5b. Verbatims solutions (Bloc 9)

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json`, `03_analyse_semantique.json` |
| **Output** | 6-10 verbatims contenant des propositions concretes |
| **Technique** | Filtrage par intention (proposition/solution) + MMR |
| **Librairie** | `transformers` ou heuristiques regex, `numpy` |

**Methode de filtrage des propositions** :

Phase 1 (heuristiques) :
```python
PATTERNS_SOLUTION = [
    r'\b(il faudrait|il faut|on devrait|je propose|ma proposition)\b',
    r'\b(creer|developper|mettre en place|renforcer|augmenter|reduire)\b',
    r'\b(obligation de|droit a|garantir|assurer)\b',
    r'\b(solution|idee|piste|recommandation)\b',
]
```

Phase 2 (ML) :
- Classification zero-shot avec `CamemBERT` ou Claude : "Ce verbatim contient-il une proposition d'action concrete ?"

**Filtrage supplementaire** :
- Questions Q46 (Vos idees citoyens) et Q84 (Vos idees professionnels) = source prioritaire
- Clusters contenant "proposer", "renforcer", "developper" dans leur titre

**Schema de sortie** :
```json
{
  "verbatims_solutions": {
    "citoyens": [
      {
        "id": 345678,
        "text": "Former davantage de medecins generalistes...",
        "context_id": 396,
        "cluster_source": "Augmenter les effectifs",
        "type_solution": "mesure_effectifs",
        "confidence": 0.91
      }
    ],
    "professionnels": ["..."]
  }
}
```

#### 5c. Focus par public (Bloc 6)

| Champ | Valeur |
|---|---|
| **Input** | `01_extraction.json`, `02_statistiques.json`, `03_analyse_semantique.json` |
| **Output** | Synthese structuree par public : valorisations, difficultes, attentes, freins |
| **Technique** | Croisement segmentation x clusters x sentiment |
| **Librairie** | `pandas` |

**Methode** :
1. Filtrer les clusters par public (via `questions_citoyens` / `questions_professionnels` du mapping).
2. Pour chaque public, categoriser les clusters en :
   - **Valorisations** : clusters a tonalite positive (analyse 341 pour acces soins)
   - **Difficultes** : clusters a tonalite negative (analyse 342)
   - **Attentes** : clusters des questions voeux (analyse 439)
   - **Propositions** : clusters des questions idees (analyse 437)
3. Trier par volume decroissant dans chaque categorie.

**Schema de sortie** :
```json
{
  "focus_citoyens": {
    "valorisations": [
      {"cluster": "Soutien du medecin traitant", "volume": 4112, "verbatim_sample_id": 111}
    ],
    "difficultes": [
      {"cluster": "Trouver un specialiste", "volume": 3381, "verbatim_sample_id": 222}
    ],
    "attentes": ["..."],
    "propositions": ["..."]
  },
  "focus_professionnels": {
    "constats": ["..."],
    "attentes": ["..."],
    "propositions": ["..."]
  }
}
```

---

### ETAPE 6 -- Enrichissement LLM

**Objectif** : Utiliser Claude API pour generer les contenus redactionnels qui ne peuvent pas etre produits par le pipeline ML seul : definition thematique, encadre statistique externe, synthese narrative des enjeux, structuration des pistes de solution.

#### 6a. Definition thematique (Bloc 1)

| Champ | Valeur |
|---|---|
| **Input** | Nom de la thematique, `02_statistiques.json` (contexte volumetrique) |
| **Output** | Definition de 2-3 paragraphes + encadre "Le saviez-vous ?" |
| **Technique** | Appel Claude API avec consigne de recherche web |
| **Librairie** | `anthropic` (SDK Python) |
| **Cout** | ~0.05 EUR par appel (Claude Sonnet, ~2K tokens in + 1K out) |

**Prompt structure** :
```
Tu es un expert en politiques publiques de sante en France.
Redige une definition de la thematique "{theme_name}" dans le contexte
des Etats Generaux de la Sante et de la Protection Sociale.

La definition doit :
1. Couvrir le cadre conceptuel (2 paragraphes)
2. Situer dans le contexte francais actuel (lois, plans, chiffres recents)
3. Citer les sources (OMS, ministere, DREES, CESE...)

Produis egalement un encadre "Le saviez-vous ?" avec 3 faits marquants
et chiffres recents (2024-2025) avec leurs sources.
```

**Schema de sortie** :
```json
{
  "definition": {
    "paragraphes": ["paragraphe 1...", "paragraphe 2...", "paragraphe 3..."],
    "sources": ["OMS", "Ministere de la Sante", "DREES"]
  },
  "le_saviez_vous_bloc1": {
    "faits": [
      {"texte": "87% du territoire...", "source": "DREES 2024"}
    ]
  }
}
```

#### 6b. Encadre statistique (Bloc 4bis)

| Champ | Valeur |
|---|---|
| **Input** | Nom de la thematique, `02_statistiques.json` |
| **Output** | 3 faits statistiques contextuels (sources externes) |
| **Technique** | Appel Claude API |
| **Librairie** | `anthropic` |

Meme approche que 6a mais cible sur des statistiques complementaires a celles du Bloc 1, en lien avec les consensus identifies.

#### 6c. Synthese des enjeux (support Bloc 3)

| Champ | Valeur |
|---|---|
| **Input** | `03_analyse_semantique.json` (enjeux top 5), `05_verbatims_selectionnes.json` (samples) |
| **Output** | Description narrative de chaque enjeu (1-2 paragraphes) |
| **Technique** | Appel Claude API avec injection du referentiel |
| **Librairie** | `anthropic` |
| **Cout** | ~0.10 EUR (5 appels ou 1 appel avec les 5 enjeux) |

**Prompt** :
```
Voici le top {N} enjeux extraits de l'analyse semantique de la thematique
"{theme_name}" dans le cadre des Etats Generaux de la Sante.

Pour chaque enjeu, redige un paragraphe de synthese de 3-5 lignes qui :
- Presente l'enjeu
- Indique le volume de contributions (~{volume} verbatims)
- Mentionne les sous-themes principaux
- Reste factuel et ancre dans les donnees de la consultation

Enjeux :
{enjeux_json}
```

#### 6d. Structuration des pistes de solution (Bloc 8)

| Champ | Valeur |
|---|---|
| **Input** | `05_verbatims_selectionnes.json` (verbatims solutions) |
| **Output** | Pistes de solution categorizees (mesures educatives, organisationnelles, financieres, reglementaires) |
| **Technique** | Appel Claude API pour categorisation et synthese |
| **Librairie** | `anthropic` |

**Schema de sortie** :
```json
{
  "pistes_solutions": {
    "mesures_educatives": [
      {
        "titre": "Integrer l'education a la sante dans les programmes scolaires",
        "description": "...",
        "volume_support": 1684,
        "verbatim_ids_support": [111, 222, 333]
      }
    ],
    "mesures_organisationnelles": ["..."],
    "mesures_financieres": ["..."],
    "mesures_reglementaires": ["..."],
    "vision_systemique": ["..."]
  },
  "avertissement": "Les propositions ci-dessous sont exclusivement issues des contributions des participants."
}
```

---

## 4. Schema des artefacts produits

### 4.1 Vue d'ensemble des fichiers

```
output/
  {theme_key}/
    {timestamp}/
      MANIFEST.json                          # metadonnees du run
      01_extraction.json                     # ~5-50 MB (verbatims bruts)
      02_statistiques.json                   # ~50 KB (comptages)
      03_analyse_semantique.json             # ~200 KB (sentiment + enjeux)
      04_consensus_dissensus.json            # ~100 KB
      05_verbatims_selectionnes.json         # ~50 KB (verbatims filtres)
      06_enrichissement_llm.json             # ~30 KB (contenus generes)
      cache/
        embeddings_{theme_key}.npy           # ~38 MB pour 25K verbatims x 384 dim
        embeddings_index_{theme_key}.json    # ~500 KB
        sentiment_cache.json                 # ~5 MB
      logs/
        pipeline.log                         # log detaille
```

### 4.2 Schema du MANIFEST.json

```json
{
  "pipeline_version": "1.0.0",
  "theme_key": "3_acces_soins",
  "theme_name": "Acces aux soins et accompagnement a tous les ages de la vie",
  "timestamp_start": "2026-02-11T14:30:22Z",
  "timestamp_end": "2026-02-11T14:52:18Z",
  "duration_seconds": 1316,
  "config": {
    "top_k_enjeux": 5,
    "top_k_verbatims": 10,
    "mmr_lambda": 0.6,
    "sentiment_model": "cmarkea/distilcamembert-base-sentiment",
    "embedding_model": "paraphrase-multilingual-MiniLM-L12-v2",
    "llm_model": "claude-sonnet-4-20250514",
    "consensus_threshold": 0.75,
    "min_cluster_volume": 500
  },
  "sources": {
    "mapping_file": "themes_enriched_mapping.json",
    "referentiel_file": "referentiel_mutualite.json",
    "database": "pg-mt"
  },
  "volumes": {
    "verbatims_extraits": 24506,
    "analyses_couvertes": [341, 342, 420, 437, 439],
    "context_ids": [361, 362, 396, 397, 439, 440]
  },
  "etapes_executees": {
    "extraction": {"status": "success", "duration_s": 45},
    "statistiques": {"status": "success", "duration_s": 12},
    "analyse_semantique": {"status": "success", "duration_s": 890},
    "consensus_dissensus": {"status": "success", "duration_s": 34},
    "verbatims_selection": {"status": "success", "duration_s": 23},
    "enrichissement_llm": {"status": "success", "duration_s": 312}
  },
  "llm_usage": {
    "total_input_tokens": 12450,
    "total_output_tokens": 6780,
    "total_cost_eur": 0.28,
    "calls": 4
  }
}
```

---

## 5. Correspondance artefacts / blocs de la fiche

| Bloc | Titre | Artefact(s) source(s) | Cle(s) JSON | Phase |
|---|---|---|---|---|
| 1 | Definition | `06_enrichissement_llm.json` | `definition`, `le_saviez_vous_bloc1` | Phase 1 |
| 2 | Analyse transverse | `02_statistiques.json` + `03_analyse_semantique.json` | `volume_total`, `rang`, `distribution_globale`, `mots_cles_referentiel_top20`, `tonalite_dominante` | Phase 1 |
| 3 | Enjeux majeurs | `03_analyse_semantique.json` + `06_enrichissement_llm.json` | `enjeux_top5`, `syntheses_enjeux` | Phase 1 |
| 4 | Consensus | `04_consensus_dissensus.json` | `consensus` | Phase 2 |
| 4bis | Encadre statistique | `06_enrichissement_llm.json` | `le_saviez_vous_bloc4bis` | Phase 1 |
| 5 | Dissensus | `04_consensus_dissensus.json` | `dissensus` | Phase 2 |
| 6 | Focus publics | `05_verbatims_selectionnes.json` | `focus_citoyens`, `focus_professionnels` | Phase 1 |
| 7 | Verbatims representatifs | `05_verbatims_selectionnes.json` | `verbatims_representatifs` | Phase 2 |
| 8 | Pistes solution | `06_enrichissement_llm.json` | `pistes_solutions` | Phase 2 |
| 9 | Verbatims solutions | `05_verbatims_selectionnes.json` | `verbatims_solutions` | Phase 2 |

---

## 6. Strategie de deploiement en 3 phases

---

### Phase 1 -- Quick wins (realisable immediatement)

**Duree estimee** : 1 semaine (5 jours dev)
**Prerequis** : Python 3.10+, acces PostgreSQL, cle API Claude

**Objectif** : Produire des artefacts exploitables pour les blocs les plus simples, en utilisant uniquement les donnees deja existantes (referentiel + SQL) et Claude API.

#### Etapes incluses

| Etape | Sous-etape | Description | Effort |
|---|---|---|---|
| 1 | 1a, 1b, 1c, 1d | Extraction complete | 1 jour |
| 2 | 2a, 2b, 2c, 2d | Statistiques et volumetrie | 0.5 jour |
| 3 | 3b | Detection enjeux (sur referentiel existant, sans ML) | 0.5 jour |
| 5 | 5c | Focus par public (croisement segmentation x clusters) | 0.5 jour |
| 6 | 6a, 6b | Definition et encadre statistique (Claude API) | 0.5 jour |
| - | - | Structure du pipeline, CLI, MANIFEST | 1 jour |
| - | - | Tests et documentation | 1 jour |

#### Blocs alimentes en phase 1

- **Bloc 1** (Definition) : entierement via Claude API
- **Bloc 2** (Analyse transverse) : volumes, rang, formulations (TF-IDF basique), repartition -- la tonalite sera descriptive (basee sur l'analyse des clusters positifs/negatifs) sans modele ML
- **Bloc 3** (Enjeux) : top 5 enjeux par score pondere sur le referentiel existant
- **Bloc 4bis** (Encadre stats) : via Claude API
- **Bloc 6** (Focus publics) : structure par public basee sur le mapping questions/public

#### Librairies phase 1

```
psycopg2-binary==2.9.9
pandas==2.2.0
scikit-learn==1.4.0      # TF-IDF
anthropic==0.40.0         # Claude API
pyyaml==6.0.1            # config
python-dotenv==1.0.0     # env vars
```

#### Structure de code phase 1

```
pipeline/
  __init__.py
  config.py              # chargement config YAML + env
  cli.py                 # point d'entree : python -m pipeline --theme 3_acces_soins
  steps/
    __init__.py
    step1_extraction.py
    step2_statistics.py
    step3_semantics.py   # phase 1 : scoring referentiel seul
    step5_verbatims.py   # phase 1 : focus publics uniquement
    step6_llm.py
  utils/
    db.py                # connexion PostgreSQL
    io.py                # lecture/ecriture JSON
    logging.py           # configuration logs
  data/
    themes_enriched_mapping.json
    referentiel_mutualite.json
    pipeline_config.yaml
```

#### CLI d'execution

```bash
# Executer le pipeline complet pour une thematique
python -m pipeline --theme 3_acces_soins

# Executer uniquement certaines etapes
python -m pipeline --theme 3_acces_soins --steps 1,2,3

# Relancer une etape avec le cache
python -m pipeline --theme 3_acces_soins --steps 6 --use-cache

# Lister les thematiques disponibles
python -m pipeline --list-themes
```

---

### Phase 2 -- Enrichissements ML (2 semaines)

**Duree estimee** : 2 semaines (10 jours dev)
**Prerequis** : Phase 1 operationnelle, ~10 GB disque pour les modeles

**Objectif** : Ajouter les analyses ML/NLP qui enrichissent significativement la qualite des artefacts : sentiment analysis, embeddings, selection de verbatims par MMR, detection automatisee consensus/dissensus.

#### Etapes ajoutees

| Etape | Sous-etape | Description | Effort |
|---|---|---|---|
| 3 | 3a | Sentiment analysis (distilcamembert) | 2 jours |
| 3 | 3c | Embeddings sentence-transformers | 1 jour |
| 4 | 4a, 4b, 4c | Consensus / dissensus automatises | 3 jours |
| 5 | 5a | Verbatims representatifs (MMR) | 1.5 jours |
| 5 | 5b | Verbatims solutions (filtrage intentions) | 1 jour |
| 6 | 6c, 6d | Synthese enjeux + pistes solutions (Claude) | 1 jour |
| - | - | Optimisations (caching, batch processing) | 0.5 jour |

#### Nouveaux blocs alimentes

- **Bloc 2** enrichi : tonalite basee sur le modele de sentiment (au lieu de l'heuristique)
- **Bloc 4** (Consensus) : detection automatisee avec scoring de confiance
- **Bloc 5** (Dissensus) : detection automatisee des tensions
- **Bloc 7** (Verbatims representatifs) : selection MMR diversifiee
- **Bloc 8** (Pistes solution) : structuration par Claude a partir des verbatims filtres
- **Bloc 9** (Verbatims solutions) : filtrage par detection d'intention

#### Librairies supplementaires phase 2

```
transformers==4.46.0         # CamemBERT / distilcamembert
torch==2.5.0                 # backend CPU
sentence-transformers==3.3.0 # embeddings multilingues
spacy==3.8.0                 # tokenisation FR
numpy==1.26.0                # calcul matriciel
tqdm==4.66.0                 # barres de progression
```

**Installation du modele spaCy** :
```bash
python -m spacy download fr_core_news_sm
```

#### Architecture de cache phase 2

Pour eviter de recalculer les embeddings et sentiments a chaque run :

```python
class CacheManager:
    """Gere le cache des calculs couteux (embeddings, sentiments)."""

    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir

    def get_embeddings(self, theme_key: str) -> Optional[np.ndarray]:
        """Charge les embeddings depuis le cache s'ils existent."""
        path = self.cache_dir / f"embeddings_{theme_key}.npy"
        if path.exists():
            return np.load(path)
        return None

    def save_embeddings(self, theme_key: str, embeddings: np.ndarray):
        """Sauvegarde les embeddings dans le cache."""
        np.save(self.cache_dir / f"embeddings_{theme_key}.npy", embeddings)

    def get_sentiments(self, theme_key: str) -> Optional[dict]:
        """Charge les sentiments depuis le cache."""
        path = self.cache_dir / f"sentiments_{theme_key}.json"
        if path.exists():
            with open(path) as f:
                return json.load(f)
        return None
```

#### Performance attendue phase 2 (laptop CPU, 25K verbatims)

| Operation | Duree estimee | Cacheable |
|---|---|---|
| Sentiment analysis (distilcamembert) | 90-120 min | Oui |
| Embeddings (MiniLM-L12) | 2-4 min | Oui |
| Consensus/dissensus (calcul) | 5-10 sec | Non (rapide) |
| Selection MMR | 10-30 sec | Non (rapide) |
| Appels Claude (4 appels) | 30-60 sec | Oui (par version) |
| **Total premier run** | **~100-130 min** | |
| **Runs suivants (avec cache)** | **~2-5 min** | |

---

### Phase 3 -- Automatisation complete (3-4 semaines)

**Duree estimee** : 3-4 semaines (15-20 jours dev)
**Prerequis** : Phases 1 et 2 validees sur au moins 3 thematiques

**Objectif** : Automatiser l'ensemble du flux de bout en bout, du declenchement du pipeline a la generation du document DOCX/PDF final, avec monitoring et gestion des erreurs.

#### Fonctionnalites ajoutees

| Fonctionnalite | Description | Effort |
|---|---|---|
| Generation DOCX automatisee | Fusion artefacts JSON dans le template python-docx existant | 3 jours |
| Pipeline batch (12 themes) | Execution sequentielle/parallele des 12 thematiques | 1 jour |
| Dashboard de suivi | Script de synthese des artefacts produits pour toutes les thematiques | 2 jours |
| Validation qualite | Tests automatiques sur les artefacts (volumes coherents, pas de champs vides) | 2 jours |
| Comparaison inter-themes | Artefact transversal comparant les 12 themes entre eux | 2 jours |
| Exploitation embeddings existants | Integration des embeddings `analyse_formatteddataembeddings` de la BDD | 2 jours |
| Versionnement Git des artefacts | Commit automatique des artefacts produits | 1 jour |
| Optimisation sentiment (GPU optionnel) | Support GPU si disponible, sinon CPU avec batching optimise | 1 jour |
| Documentation operateur | Guide d'utilisation, troubleshooting, FAQ | 2 jours |

#### Architecture cible phase 3

```
pipeline/
  __init__.py
  config.py
  cli.py
  orchestrator.py          # execution du pipeline complet
  steps/
    step1_extraction.py
    step2_statistics.py
    step3_semantics.py
    step4_consensus.py
    step5_verbatims.py
    step6_llm.py
  generators/
    docx_generator.py      # generation DOCX depuis artefacts
    md_generator.py         # generation Markdown depuis artefacts
    dashboard.py            # synthese multi-themes
  validators/
    artifact_validator.py   # schemas JSON validation
    quality_checks.py       # tests de coherence
  utils/
    db.py
    io.py
    cache.py
    logging.py
    embeddings.py           # interface unifiee (local + BDD)
  data/
    themes_enriched_mapping.json
    referentiel_mutualite.json
    pipeline_config.yaml
  tests/
    test_extraction.py
    test_statistics.py
    test_consensus.py
    test_verbatims.py
    conftest.py
```

#### Generateur DOCX automatise

Le generateur DOCX prend les 6 artefacts JSON et produit directement le document final en reutilisant le style bluenove existant (code `generate_docx_prevention.py` et `generate_docx_acces_soins.py`).

```python
class FicheThematiqueGenerator:
    """Genere une fiche thematique DOCX a partir des artefacts du pipeline."""

    def __init__(self, artefacts_dir: Path, template_style: str = "bluenove"):
        self.artefacts = self._load_artefacts(artefacts_dir)
        self.style = template_style

    def generate(self, output_path: Path):
        doc = Document()
        self._apply_styles(doc)
        self._bloc1_definition(doc)
        self._bloc2_analyse_transverse(doc)
        self._bloc3_enjeux(doc)
        self._bloc4_consensus(doc)
        self._bloc4bis_encadre_stats(doc)
        self._bloc5_dissensus(doc)
        self._bloc6_focus_publics(doc)
        self._bloc7_verbatims_representatifs(doc)
        self._bloc8_pistes_solutions(doc)
        self._bloc9_verbatims_solutions(doc)
        doc.save(output_path)
```

#### Execution batch

```bash
# Generer toutes les fiches
python -m pipeline --all-themes --output-format docx

# Generer le dashboard comparatif
python -m pipeline --dashboard --output dashboard_12_themes.html

# Regenerer uniquement les etapes LLM (si le prompt a change)
python -m pipeline --all-themes --steps 6 --use-cache --force-llm
```

---

## 7. Estimation de l'effort

### 7.1 Resume par phase

| Phase | Duree | Effort (j/h) | Blocs couverts | % automatisation |
|---|---|---|---|---|
| **Phase 1** : Quick wins | 1 semaine | 5 jours | 1, 2, 3 (partiel), 4bis, 6 (partiel) | ~40% |
| **Phase 2** : Enrichissements ML | 2 semaines | 10 jours | Tous les 9 blocs | ~75% |
| **Phase 3** : Automatisation complete | 3-4 semaines | 15-20 jours | Tous + DOCX + batch + monitoring | ~95% |
| **Total** | 6-7 semaines | 30-35 jours | | |

### 7.2 Detail par competence

| Competence | Phase 1 | Phase 2 | Phase 3 | Total |
|---|---|---|---|---|
| Python / architecture | 2 j | 2 j | 5 j | 9 j |
| SQL / PostgreSQL | 1.5 j | 0.5 j | 1 j | 3 j |
| NLP / ML | 0 j | 5 j | 2 j | 7 j |
| Integration LLM (Claude API) | 0.5 j | 1 j | 1 j | 2.5 j |
| Tests / QA | 0.5 j | 1 j | 3 j | 4.5 j |
| Documentation | 0.5 j | 0.5 j | 3 j | 4 j |

### 7.3 Couts d'execution recurrents

| Poste | Cout par fiche | Cout pour 12 fiches |
|---|---|---|
| Claude API (Sonnet) | ~0.30 EUR | ~3.60 EUR |
| Temps calcul CPU (laptop) | ~2h premier run | ~24h (sequentiel) / ~6h (4 en parallele) |
| Temps calcul CPU (avec cache) | ~5 min | ~1h |
| Stockage artefacts | ~100 MB | ~1.2 GB |

### 7.4 Retour sur investissement

| Metrique | Avant pipeline | Apres pipeline (phase 2+) |
|---|---|---|
| Temps par fiche | 4-8 heures | 30-60 min (revision humaine) |
| Reproductibilite | Faible | Totale |
| Tracabilite | Manuelle | Automatique (MANIFEST) |
| Couverture verbatims | ~500 lus manuellement | 100% analyses, top-K selectionnes |
| Coherence inter-fiches | Variable | Garantie par le pipeline |

---

## 8. Decisions d'architecture (ADR)

### ADR-001 : Artefacts JSON intermediaires plutot que pipeline monolithique

**Contexte** : Le pipeline pourrait etre un script unique qui produit directement le DOCX.

**Decision** : Chaque etape produit un fichier JSON autonome, et le generateur DOCX est un consommateur independant de ces artefacts.

**Raisons** :
- Permet de relancer une etape sans tout recalculer
- Les artefacts JSON sont inspectables et auditables par un humain
- Un LLM peut consommer directement les JSON pour rediger
- Facilite les tests unitaires etape par etape
- Decouple l'analyse de la mise en forme

**Consequences** :
- Legere surcharge de stockage (~200 MB par thematique)
- Necessite un schema JSON documente pour chaque artefact

---

### ADR-002 : Sentiment analysis avec distilcamembert plutot que CamemBERT complet

**Contexte** : CamemBERT base (440MB) offre de meilleures performances mais est plus lent en CPU. distilcamembert (165MB) est 2x plus rapide.

**Decision** : Utiliser `cmarkea/distilcamembert-base-sentiment` en phase 2, avec possibilite de passer a CamemBERT en phase 3 si GPU disponible.

**Raisons** :
- Contrainte laptop : pas de GPU obligatoire
- Le sentiment n'est pas le coeur de la fiche (il alimente principalement le Bloc 2)
- Le gain de precision de CamemBERT complet ne justifie pas le 2x de temps CPU
- Le cache rend le premier calcul acceptable (100-120 min)

---

### ADR-003 : Selection de verbatims par MMR plutot que par LLM

**Contexte** : On pourrait demander a Claude de selectionner les meilleurs verbatims directement.

**Decision** : Utiliser MMR (Maximal Marginal Relevance) algorithmique pour la pre-selection, puis optionnellement faire valider/affiner par un humain ou Claude.

**Raisons** :
- MMR est deterministe et reproductible
- Pas de cout API recurrent pour la selection
- L'algorithme optimise explicitement diversite + representativite
- 25K verbatims ne tiennent pas dans un prompt Claude

---

### ADR-004 : Cache obligatoire pour embeddings et sentiments

**Contexte** : Les embeddings et sentiments sont les calculs les plus couteux en temps.

**Decision** : Implementer un systeme de cache fichier (numpy pour embeddings, JSON pour sentiments) avec invalidation explicite.

**Raisons** :
- Un premier run de 100 min est acceptable, mais pas a chaque execution
- Les verbatims d'une thematique ne changent pas entre deux runs (donnees statiques)
- Le cache reduit le temps de re-execution de 100 min a 5 min

**Invalidation** :
- Si les context_ids resolus changent (mapping modifie)
- Si le modele d'embedding/sentiment est mis a jour
- Si l'utilisateur force la re-execution (`--no-cache`)

---

### ADR-005 : Utilisation de sentence-transformers locaux plutot que des embeddings BDD existants en phase 1-2

**Contexte** : La table `analyse_formatteddataembeddings` contient deja 284K embeddings. Cependant, leur dimension, modele source et qualite sont inconnus.

**Decision** : Calculer des embeddings homogenes avec `paraphrase-multilingual-MiniLM-L12-v2` en local en phase 1-2. En phase 3, evaluer et potentiellement integrer les embeddings BDD.

**Raisons** :
- Maitrise du modele et de la dimension (384)
- Garantie d'homogeneite entre tous les verbatims d'une thematique
- Les embeddings BDD pourraient utiliser un modele different ou degrade

---

### ADR-006 : Heuristiques regex pour detection de solutions en phase 1, ML en phase 2

**Contexte** : La detection de verbatims contenant des propositions de solution est necessaire pour le Bloc 9.

**Decision** : Phase 1 utilise des patterns regex simples. Phase 2 ajoute optionnellement une classification zero-shot.

**Raisons** :
- Les patterns regex couvrent ~70-80% des cas (verbes d'action, locutions propositionnelles)
- Le filtrage par question source (Q46, Q84 = "Vos idees") est deja un excellent proxy
- La classification zero-shot est couteuse et apporte un gain marginal pour ce cas precis

---

## 9. Annexes

### 9.1 Configuration YAML du pipeline

```yaml
# pipeline_config.yaml

pipeline:
  version: "1.0.0"
  output_dir: "./output"
  cache_dir: "./cache"
  log_level: "INFO"

database:
  host: "${PG_HOST}"
  port: 5432
  dbname: "${PG_DBNAME}"
  user: "${PG_USER}"
  password: "${PG_PASSWORD}"

sources:
  mapping_file: "./data/themes_enriched_mapping.json"
  referentiel_file: "./data/referentiel_mutualite.json"

models:
  sentiment:
    name: "cmarkea/distilcamembert-base-sentiment"
    batch_size: 32
    max_length: 512
  embeddings:
    name: "paraphrase-multilingual-MiniLM-L12-v2"
    batch_size: 128
    dimension: 384
  spacy:
    name: "fr_core_news_sm"

llm:
  provider: "anthropic"
  model: "claude-sonnet-4-20250514"
  max_tokens: 2000
  temperature: 0.3

analysis:
  top_k_enjeux: 5
  top_k_verbatims_representatifs: 10
  top_k_verbatims_solutions: 10
  mmr_lambda: 0.6
  consensus_similarity_threshold: 0.75
  min_cluster_volume: 500
  verbatim_min_length: 50
  verbatim_max_length: 500
  sentiment_confidence_threshold: 0.6

output:
  formats: ["json"]  # phase 3 : ["json", "docx", "md"]
  include_raw_verbatims: false  # true pour debug
```

### 9.2 Mapping des tables SQL utilisees

| Table | Etape(s) | Usage |
|---|---|---|
| `analyse_formatteddata` | 1b | Extraction verbatims bruts |
| `analyse_semanticgroup` | 1c | Groupes semantiques (via referentiel JSON) |
| `analyse_semantickeyword` | 1c, 2d | Mots-cles par cluster |
| `analyse_semanticgroup_validated_formatted_data` | 1c | Comptages verbatims valides |
| `analyse_participantprofile` | 1d | Profils participants |
| `analyse_participantprofile_segmentations` | 1d | Segmentations participants |
| `analyse_segmentation` | 1d | Valeurs de segmentation |
| `analyse_segmentationcategory` | 1d | Categories de segmentation |
| `analyse_formatteddataembeddings` | 3c (phase 3) | Embeddings pre-calcules |
| `analyse_semanticanalysis` | 1c | Metadonnees analyses |

### 9.3 Modeles ML/NLP utilises

| Modele | Usage | Taille | CPU perf | Phase |
|---|---|---|---|---|
| `fr_core_news_sm` (spaCy) | Tokenisation FR, stopwords | 15 MB | Instantane | 1 |
| `cmarkea/distilcamembert-base-sentiment` | Sentiment analysis | 165 MB | ~2-5 verb/sec | 2 |
| `paraphrase-multilingual-MiniLM-L12-v2` | Embeddings phrases | 420 MB | ~100-200 verb/sec | 2 |
| `tblard/tf-allocine` (alternatif) | Sentiment analysis | 440 MB | ~1-3 verb/sec | 2 (alt.) |
| `camembert-base` (alternatif) | Classification zero-shot | 440 MB | ~1-2 verb/sec | 3 (opt.) |
| Claude Sonnet (API) | Generation redactionnelle | - | ~2-5 sec/appel | 1+ |

### 9.4 Diagramme de sequence d'un run complet

```mermaid
sequenceDiagram
    participant U as Operateur
    participant CLI as Pipeline CLI
    participant PG as PostgreSQL
    participant ML as Modeles ML
    participant LLM as Claude API
    participant FS as Fichiers sortie

    U->>CLI: python -m pipeline --theme 3_acces_soins
    CLI->>CLI: Charger config + mapping
    CLI->>CLI: Resoudre theme -> context_ids, analysis_ids

    rect rgb(230, 245, 255)
        Note over CLI,PG: ETAPE 1 - Extraction
        CLI->>PG: SELECT verbatims WHERE context_id IN (...)
        PG-->>CLI: ~25K verbatims
        CLI->>PG: SELECT segmentation participants
        PG-->>CLI: profils demographics
        CLI->>FS: 01_extraction.json
    end

    rect rgb(230, 255, 230)
        Note over CLI,FS: ETAPE 2 - Statistiques
        CLI->>CLI: Comptages, TF-IDF, rang
        CLI->>FS: 02_statistiques.json
    end

    rect rgb(255, 245, 230)
        Note over CLI,ML: ETAPE 3 - Analyse semantique
        CLI->>ML: Sentiment analysis (25K verbatims)
        ML-->>CLI: Scores sentiment
        CLI->>ML: Embeddings (25K verbatims)
        ML-->>CLI: Matrice 25K x 384
        CLI->>CLI: Scoring enjeux top-5
        CLI->>FS: 03_analyse_semantique.json
    end

    rect rgb(255, 230, 230)
        Note over CLI,FS: ETAPE 4 - Consensus/Dissensus
        CLI->>CLI: Appariement clusters inter-publics
        CLI->>CLI: Detection tensions
        CLI->>FS: 04_consensus_dissensus.json
    end

    rect rgb(245, 230, 255)
        Note over CLI,FS: ETAPE 5 - Selection verbatims
        CLI->>CLI: MMR representatifs
        CLI->>CLI: Filtrage solutions
        CLI->>CLI: Focus publics
        CLI->>FS: 05_verbatims_selectionnes.json
    end

    rect rgb(255, 255, 230)
        Note over CLI,LLM: ETAPE 6 - Enrichissement LLM
        CLI->>LLM: Prompt definition thematique
        LLM-->>CLI: Definition + Le saviez-vous
        CLI->>LLM: Prompt synthese enjeux
        LLM-->>CLI: Paragraphes enjeux
        CLI->>LLM: Prompt pistes solutions
        LLM-->>CLI: Solutions categorizees
        CLI->>FS: 06_enrichissement_llm.json
    end

    CLI->>FS: MANIFEST.json
    CLI-->>U: Pipeline termine (22 min)
```

### 9.5 Dependances Python completes

```
# requirements-phase1.txt
psycopg2-binary==2.9.9
pandas==2.2.0
scikit-learn==1.4.0
anthropic==0.40.0
pyyaml==6.0.1
python-dotenv==1.0.0

# requirements-phase2.txt (ajoute a phase 1)
transformers==4.46.0
torch==2.5.0
sentence-transformers==3.3.0
spacy==3.8.0
numpy==1.26.0
tqdm==4.66.0

# requirements-phase3.txt (ajoute a phase 2)
python-docx==1.1.0
jinja2==3.1.3        # templates optionnels
jsonschema==4.21.0   # validation artefacts
pytest==8.0.0
pytest-cov==4.1.0
```

### 9.6 Variables d'environnement

```bash
# .env (ne pas committer)
PG_HOST=localhost
PG_PORT=5432
PG_DBNAME=assembl
PG_USER=analyste
PG_PASSWORD=***
ANTHROPIC_API_KEY=sk-ant-***
```

### 9.7 Glossaire

| Terme | Definition |
|---|---|
| **Verbatim** | Reponse textuelle brute d'un participant a une question ouverte |
| **Cluster / Groupe semantique** | Regroupement thematique de verbatims similaires (produit par l'analyse semantique Assembl) |
| **Referentiel** | Arbre hierarchique des groupes semantiques d'une analyse |
| **Context ID** | Identifiant d'une question/sous-question dans la base Assembl |
| **Analysis ID** | Identifiant d'une analyse semantique (1 analyse peut couvrir plusieurs contexts) |
| **MMR** | Maximal Marginal Relevance : algorithme de selection optimisant diversite + pertinence |
| **TF-IDF** | Term Frequency - Inverse Document Frequency : mesure d'importance des termes |
| **Artefact** | Fichier JSON produit par une etape du pipeline |
| **Fiche thematique** | Document de synthese analysant une thematique de la consultation |
| **MCP pg-mt** | Serveur MCP (Model Context Protocol) donnant acces a la base PostgreSQL |

---

*Document produit le 2026-02-11. Auteur : Pipeline Architecture Agent.*
*Sources : cartographie-bdd-assembl.md, themes_enriched_mapping.json, referentiel_mutualite.json, fiches thematiques Prevention et Acces aux soins.*
