# Note méthodologique : Pipeline NLP d'analyse des consultations citoyennes

**Projet : États Généraux de la Santé et de la Protection Sociale**
**Date : 12 février 2026**

---

## 1. Contexte et objectifs

### 1.1 La consultation

Les États Généraux de la Santé et de la Protection Sociale constituent une consultation publique nationale organisée par la Mutualité Française. Elle recueille les contributions de deux publics distincts :

- **Citoyens** : répondant à des questions ouvertes sur leur vécu, leurs attentes et leurs idées
- **Professionnels de santé** : apportant leur expertise sur les pratiques, les contraintes et les propositions d'amélioration

La consultation couvre **12 thématiques** (accès aux soins, prévention, financement, santé au travail, efficience, etc.), chacune déclinée en plusieurs questions. L'ensemble représente **plus de 700 000 verbatims** stockés dans une base PostgreSQL.

### 1.2 Objectif du pipeline

Produire pour chaque thématique une **fiche thématique** structurée en 9 blocs, combinant analyse quantitative et qualitative :

1. Définition de la thématique
2. Analyse de la consultation (volume, tonalité, formulations dominantes)
3. Enjeux majeurs (scoring composite)
4. Consensus citoyens-professionnels (convergences)
5. Dissensus (divergences)
6. Focus par publics (avec tonalité différenciée)
7. Verbatims représentatifs
8. Pistes de solution
9. Verbatims solutions

Le pipeline doit être **reproductible** (exécutable thème par thème), **exhaustif** (traiter l'intégralité des verbatims, pas des échantillons) et **transparent** (chaque résultat est traçable à sa source et sa méthode).

---

## 2. Architecture du pipeline

### 2.1 Vue d'ensemble

Le pipeline est structuré en **5 étapes** séquentielles, chacune produisant un artefact JSON :

```
Step 1: Extraction        → 01_extraction.json
Step 2: Statistiques      → 02_statistics.json      (TF-IDF + Enjeux)
Step 3: Analyse croisée   → 03_cross_segment.json   (Chi²)
Step 4: Tonalité          → 04_tonality.json         (Claude Batch API)
Step 5: Sélection         → 05_verbatim_selection.json (MMR)
```

### 2.2 Sources de données

| Source | Description | Accès |
|--------|-------------|-------|
| **Base PostgreSQL** (pg-mt) | Verbatims bruts (`analyse_formatteddata`), groupes sémantiques (`analyse_semanticgroup`), associations validées (`analyse_semanticgroup_validated_formatted_data`) | MCP Streamable HTTP (JSON-RPC + SSE, Basic auth) |
| **Référentiel sémantique** | `referentiel_mutualite.json` — structure hiérarchique pré-calculée des groupes sémantiques avec comptages récursifs, par analyse | Fichier local (exporté de la plateforme) |
| **Mapping thème-questions** | `themes_enriched_mapping.json` — correspondance entre thèmes, questions, context_ids et analysis_ids | Fichier local (construit manuellement) |

### 2.3 Configuration

Tous les paramètres du pipeline sont centralisés dans `pipeline/pipeline_config.yaml` :

```yaml
models:
  embeddings: paraphrase-multilingual-MiniLM-L12-v2 (384 dim.)
  claude_batch: claude-haiku-4-5-20251001
analysis:
  tfidf: { max_features: 500, ngram_range: [1,3], min_df: 3, max_df: 0.85 }
  enjeux_scoring: { volume: 0.5, transversalite: 0.2, richesse: 0.2, profondeur: 0.1 }
  chi2: { significance_level: 0.05 }
  verbatim_selection: { mmr_lambda: 0.6, n_candidates: 0.10, n_select: 10 }
```

---

## 3. Étape 1 — Extraction des données

### 3.1 Méthode

L'extraction récupère l'intégralité des verbatims pour une thématique donnée depuis la base PostgreSQL. Deux modes sont disponibles :

- **Mode échantillon** : 200 verbatims aléatoires par segment (prototypage rapide)
- **Mode exhaustif** : tous les verbatims, extraits par chunks de 10 000 pour éviter les timeouts

La requête SQL filtre sur les `context_id` correspondant à la thématique et exclut les verbatims vides ou trop courts (< 5 caractères après trim).

### 3.2 Choix techniques

**Pourquoi des chunks de 10 000 ?** Le endpoint MCP Streamable HTTP impose des limites de taille de réponse. Les réponses de plus de ~15 000 lignes provoquent des timeouts ou des erreurs de parsing SSE. Le chunking par `LIMIT/OFFSET` sur `ORDER BY fd.id` garantit un ordre stable et une couverture exhaustive.

**Pourquoi extraire tous les verbatims ?** Les analyses statistiques (TF-IDF, tonalité, centroïde MMR) sont sensibles à la taille de l'échantillon. Sur un corpus de 147K verbatims, un échantillon de 200 ne capture pas les termes rares mais significatifs ni les nuances de distribution.

### 3.3 Volumes typiques

| Thématique | Citoyens | Professionnels | Total |
|------------|----------|----------------|-------|
| Accès aux soins | 64 254 | 18 234 | 82 488 |
| Prévention | 125 061 | 22 331 | 147 392 |

---

## 4. Étape 2 — Statistiques (TF-IDF + Enjeux)

### 4.1 TF-IDF : formulations dominantes

#### Méthode

L'analyse TF-IDF (Term Frequency — Inverse Document Frequency) identifie les termes et expressions caractéristiques du corpus. L'implémentation est **sans dépendance scikit-learn** pour réduire l'empreinte :

1. **Tokenisation** : minuscules, suppression de la ponctuation, conservation des caractères accentués français
2. **Stopwords** : liste de 90 mots-outils français (articles, pronoms, auxiliaires, conjonctions)
3. **N-grams** : unigrammes, bigrammes et trigrammes (1-3 mots)
4. **Filtrage** : `min_df` adaptatif + `max_df` à 85 %
5. **Scoring** : TF(terme, doc) × log(N / (1 + DF(terme)))

#### min_df adaptatif

Le seuil minimum de fréquence documentaire est adapté au volume du corpus pour filtrer le bruit :

| Volume corpus | min_df |
|---------------|--------|
| > 50 000 verbatims | 0,1 % du corpus (ex. : 147 pour 147K) |
| 10 000 – 50 000 | 0,2 % du corpus |
| 1 000 – 10 000 | 5 documents minimum |
| < 1 000 | 3 documents minimum |

**Justification** : sur un corpus de 147K documents, un terme qui apparaît dans 50 documents (0,03 %) est statistiquement insignifiant et souvent un artefact (faute d'orthographe, formulation idiosyncrasique). Le seuil de 0,1 % garantit que seuls les termes présents dans au moins ~150 contributions sont retenus, tout en conservant les signaux faibles pertinents.

#### Limites

- **Pas de lemmatisation** : "accompagnement" et "accompagner" sont comptés séparément. Ce choix est délibéré : dans le contexte d'une consultation citoyenne, la forme exacte utilisée est porteuse de sens (le substantif "accompagnement" traduit un besoin, le verbe "accompagner" une action).
- **Sensibilité aux formulations longues** : les trigrammes peuvent introduire du bruit sur les corpus hétérogènes. Le filtrage par min_df limite cet effet.

### 4.2 Scoring des enjeux

#### Méthode

Les enjeux sont identifiés à partir des **groupes sémantiques de niveau 1** du référentiel (pré-calculés par la plateforme bluenove). Chaque groupe reçoit un score composite :

```
Score = 0,50 × Volume_normalisé
      + 0,20 × Transversalité
      + 0,20 × Richesse_sémantique
      + 0,10 × Profondeur
```

| Dimension | Calcul | Intuition |
|-----------|--------|-----------|
| **Volume** (50 %) | nb_verbatims / max(nb_verbatims) | Importance quantitative : plus un enjeu mobilise de contributions, plus il est saillant |
| **Transversalité** (20 %) | nb_analyses_présentes / nb_analyses_total | Un enjeu qui traverse plusieurs questions/analyses est structurel, pas conjoncturel |
| **Richesse sémantique** (20 %) | nb_sous-groupes / max(nb_sous-groupes) | Un enjeu avec de nombreux sous-thèmes est multidimensionnel et complexe |
| **Profondeur** (10 %) | profondeur_arbre / max(profondeur_arbre) | Une hiérarchie profonde indique un sujet finement structuré par les analystes |

#### Justification des poids

La pondération accorde la priorité au **volume** (50 %) car dans une consultation citoyenne, la masse des contributions est le signal principal de préoccupation. La **transversalité** et la **richesse sémantique** (20 % chacune) permettent de distinguer les enjeux structurels des enjeux ponctuels. La **profondeur** (10 %) est un signal faible : elle dépend en partie du travail d'analyse humaine en amont.

#### Limites

- Les groupes sémantiques sont pré-calculés par la plateforme : le pipeline ne crée pas de nouvelles catégorisations mais exploite celles existantes.
- La transversalité est limitée aux analyses rattachées à la thématique (3 à 5 analyses par thème). Avec peu d'analyses, un groupe présent dans 2 sur 4 obtient 0,50 — ce qui peut surestimer sa transversalité réelle.
- Le score composite ne prend pas en compte la tonalité ni la qualité des verbatims.

---

## 5. Étape 3 — Analyse croisée citoyens vs professionnels (Chi²)

### 5.1 Méthode

L'analyse compare les **distributions de groupes sémantiques** entre citoyens et professionnels à l'aide du test du Chi² d'indépendance (test de Pearson).

1. **Table de contingence** : pour chaque groupe sémantique, comptage des verbatims validés par segment (citoyen vs professionnel)
2. **Test global** : `chi2_contingency` de scipy sur la table complète
3. **Divergences par groupe** : calcul du différentiel de pourcentage (% citoyens − % professionnels)

#### Classification des résultats

- **Convergences** : groupes avec |diff| < 3 % et plus de 10 verbatims au total
- **Divergences fortes** : groupes avec |diff| ≥ 3 %

### 5.2 Choix techniques

**Pourquoi le Chi² et pas un test de proportions bilatéral par groupe ?** Le Chi² global donne d'abord une réponse binaire : les deux populations ont-elles des distributions significativement différentes ? (Réponse systématique : oui, avec p < 0,001 sur ces volumes). Les différentiels par groupe sont ensuite descriptifs — ils identifient les sources de la divergence.

**Pourquoi un seuil de 3 % ?** Sur des corpus de 60 000+ citoyens et 10 000+ professionnels, des différences de 1 à 2 % sont souvent statistiquement significatives mais substantivement faibles. Le seuil de 3 % sélectionne les écarts structurellement interprétables. Ce seuil pourrait être formalisé via un test post-hoc (résidus standardisés de Pearson), ce qui constitue une amélioration possible.

### 5.3 Limites

- Les groupes sémantiques ne sont pas identiques entre les questions citoyens et professionnels : certains groupes n'existent que dans un segment. Cela produit des "divergences" de type 9,5 % vs 0 % qui ne traduisent pas un désaccord mais une asymétrie structurelle des questions posées.
- Le Chi² est sensible aux grands effectifs : avec 70 000+ observations, presque toute différence est statistiquement significative. L'interprétation doit se concentrer sur la **taille de l'effet** (le différentiel de pourcentage), pas sur la significativité.

---

## 6. Étape 4 — Analyse de tonalité (Claude Batch API)

### 6.1 Méthode

Chaque verbatim est classifié selon **8 catégories de tonalité** par le modèle Claude Haiku 4.5 via l'API Batch d'Anthropic :

| Tonalité | Définition |
|----------|------------|
| **Revendicatif** | Exprime une demande, une revendication, un "il faut" |
| **Constructif** | Propose une solution, une amélioration concrète |
| **Pragmatique** | Analyse factuelle, raisonnement coût/bénéfice |
| **Témoignage vécu** | Partage d'expérience personnelle |
| **Inquiétude** | Exprime une crainte, une peur pour l'avenir |
| **Satisfaction** | Exprime un contentement, une reconnaissance |
| **Indignation** | Exprime une colère, un sentiment d'injustice |
| **Factuel** | Constat neutre, description sans émotion |

#### Prompt

Le modèle reçoit un system prompt définissant les 8 catégories avec des exemples, et chaque verbatim comme message utilisateur. La réponse attendue est un objet JSON avec la tonalité dominante, un score de confiance et la tonalité secondaire.

#### Traitement par batch

L'API Batch d'Anthropic impose une limite de **100 000 requêtes par batch**. Les corpus dépassant cette limite sont automatiquement découpés en plusieurs batches. Exemple pour la Prévention (147 392 verbatims) : 2 batches de 100 000 et 47 392 requêtes.

#### Post-traitement

1. **Parsing tolérant** : extraction JSON avec fallback regex en cas de réponse non-standard
2. **Normalisation des labels** : correction des variantes orthographiques (ex. : "temoignage_vecu" → "témoignage vécu", "constat" → "factuel", "revendindicatif" → "revendicatif")
3. **Agrégation** : distribution globale, par segment (citoyens/professionnels), par contexte (question)

### 6.2 Choix techniques

**Pourquoi Claude Haiku 4.5 et pas un modèle local ?**

Quatre options ont été évaluées :

| Option | Avantages | Inconvénients |
|--------|-----------|---------------|
| Claude Haiku 4.5 (Batch API) | Qualité optimale sur le français, compréhension fine des nuances, 8 catégories ad hoc | Coût API (~3 $ pour 150K verbatims), dépendance réseau, délai batch |
| DistilCamemBERT-sentiment (local) | Gratuit, rapide, offline | 3 classes seulement (positif/négatif/neutre), pas de catégorisation fine |
| Zero-shot CamemBERT-NLI (local) | Catégories personnalisables, gratuit | Qualité insuffisante sur les catégories complexes (ex. : "revendicatif" vs "indignation"), lent |
| Hybride sentiment + zero-shot (local) | Compromis coût/qualité | Complexité d'intégration, résultats non comparables entre thématiques |

Le choix s'est porté sur **Claude Haiku 4.5** pour :
- La **qualité de classification** : le modèle comprend les subtilités du français (registres de langue, ironie, revendications implicites)
- Le **traitement exhaustif** : l'API Batch permet de traiter l'intégralité du corpus en un seul passage, garantissant la cohérence
- Le **coût maîtrisé** : Haiku 4.5 en mode batch coûte environ 0,025 $/1K tokens input + 0,0125 $/1K tokens output, soit ~3 $ pour 150K verbatims courts
- La **reproductibilité** : même modèle, même prompt, même date pour tous les verbatims d'une thématique

**Pourquoi 8 catégories ?** La grille à 8 tonalités a été conçue spécifiquement pour les consultations citoyennes, où les registres d'expression sont plus nuancés qu'un simple positif/négatif. Elle distingue notamment :
- Le **revendicatif** (demande d'action) de l'**indignation** (émotion de colère) — distinction cruciale pour l'action publique
- Le **constructif** (proposition de solution) du **pragmatique** (analyse coût/bénéfice) — important pour identifier les pistes d'action
- Le **factuel** (description neutre) du **témoignage vécu** (expérience personnelle) — pour distinguer les constats des récits individuels

### 6.3 Limites

- **Confiance du modèle** : le score de confiance retourné par Haiku n'est pas toujours calibré. Sur les corpus analysés, la confiance moyenne oscille autour de 0,50, ce qui indique que le modèle hésite souvent entre deux catégories proches.
- **Biais du modèle** : Claude peut surreprésenter la catégorie "revendicatif" sur les textes courts contenant "il faut" ou des impératifs, même quand le ton est davantage constructif.
- **Pas de validation humaine systématique** : la classification n'a pas été comparée à un gold standard annoté manuellement. Une validation sur un échantillon de 200 verbatims par thématique serait souhaitable.
- **Verbatims problématiques** : les textes très courts (< 10 mots), incomplets ou hors-sujet génèrent parfois des réponses non-parsables (< 0,05 % des cas, traités comme "inconnu").

---

## 7. Étape 5 — Sélection de verbatims (MMR)

### 7.1 Méthode

La sélection des verbatims représentatifs utilise l'algorithme **Maximal Marginal Relevance** (Carbonell & Goldstein, 1998), qui optimise conjointement la **représentativité** et la **diversité** :

```
Score(v) = λ × sim(v, centroïde) − (1−λ) × max sim(v, sélectionnés)
```

Avec λ = 0,6 (légère préférence pour la représentativité).

#### Processus détaillé

1. **Filtrage** : verbatims de 50 à 500 caractères (exclure les trop courts/longs)
2. **Encodage** : tous les verbatims filtrés sont encodés en vecteurs 384 dimensions via `paraphrase-multilingual-MiniLM-L12-v2`
3. **Centroïde** : moyenne des embeddings de l'ensemble du corpus filtré (pas d'un échantillon)
4. **Pré-sélection** : les 10 % plus proches du centroïde constituent le pool de candidats
5. **MMR itératif** : sélection séquentielle de 10 verbatims, chacun maximisant le score MMR

### 7.2 Choix techniques

**Pourquoi `paraphrase-multilingual-MiniLM-L12-v2` ?**

| Modèle | Dimensions | Multilingue | Vitesse | Qualité FR |
|--------|-----------|-------------|---------|-----------|
| paraphrase-multilingual-MiniLM-L12-v2 | 384 | Oui (50+ langues) | Rapide | Bonne |
| camembert-base | 768 | Non (FR seul) | Moyen | Excellente |
| all-MiniLM-L6-v2 | 384 | Non (EN) | Très rapide | Faible sur FR |
| multilingual-e5-large | 1024 | Oui | Lent | Très bonne |

Le choix de MiniLM multilingue offre le meilleur compromis : bonne qualité sur le français (entraîné sur des corpus parallèles incluant le français), dimensions compactes (384 vs 768/1024) permettant de traiter 100K+ verbatims en mémoire, et vitesse d'encodage élevée (encodage de 130K verbatims en ~180s).

**Pourquoi un pool de 10 % ?** L'algorithme MMR a une complexité O(n × k) où n est le nombre de candidats et k le nombre de sélections. Sur 130K verbatims, un pool complet prendrait des heures. Le pool de 10 % (13K candidats) réduit le temps à ~200s tout en couvrant la diversité thématique : les verbatims exclus (les 90 % les plus éloignés du centroïde) sont par définition atypiques et non représentatifs du consensus.

**Pourquoi λ = 0,6 ?** Une valeur de 0,5 donnerait un poids égal à la représentativité et à la diversité. λ = 0,6 privilégie légèrement la représentativité, ce qui produit des verbatims plus "typiques" de la thématique. Pour une consultation citoyenne, capter le consensus est plus important que montrer la diversité marginale.

### 7.3 Limites

- **Encodage sans contexte** : les embeddings sont calculés indépendamment pour chaque verbatim, sans prise en compte de la question posée. Un même texte peut avoir des significations différentes selon le contexte de la question.
- **Biais de longueur** : le filtre [50-500 caractères] exclut les contributions très courtes (souvent des mots-clés) et très longues (souvent des témoignages détaillés). Ces contributions sont sous-représentées dans la sélection.
- **Centroïde moyenné** : la moyenne des embeddings capture le "centre de gravité" du corpus mais pas les clusters thématiques. Un verbatim proche du centroïde peut être un mélange de thèmes plutôt qu'un représentant clair d'un thème dominant.
- **10 verbatims par segment** : ce nombre est un paramètre de la fiche thématique (contrainte éditoriale), pas un optimum statistique.

---

## 8. Contraintes et limites transversales

### 8.1 Contraintes techniques

| Contrainte | Impact | Mitigation |
|-----------|--------|------------|
| **Taille des réponses MCP** | Extraction par chunks de 10K maximum | Pagination par `LIMIT/OFFSET` avec `ORDER BY id` |
| **Limite batch Anthropic** | 100K requêtes max par batch | Découpage automatique en multi-batches |
| **Mémoire RAM** | Les embeddings de 130K+ verbatims (384 dims × float32) occupent ~200 MB | Encodage par batches de 512 |
| **Temps de traitement batch** | 1 à 6 heures pour 150K verbatims | Polling asynchrone avec sauvegarde des batch IDs |

### 8.2 Limites méthodologiques

**Absence de lemmatisation** : le TF-IDF opère sur les formes fléchies, ce qui disperse le signal entre "prévenir", "prévention", "préventif". Ce choix est assumé pour préserver les nuances d'usage mais introduit un biais vers les formes nominales (plus fréquentes dans les discours courts).

**Dépendance au référentiel existant** : les enjeux sont scorés à partir des groupes sémantiques pré-calculés par la plateforme bluenove. Le pipeline n'effectue pas de clustering non supervisé. Tout enjeu non identifié dans le référentiel échappe à l'analyse.

**Pas de détection de doublons** : certains participants soumettent des contributions identiques ou quasi-identiques. Sur les grands volumes (>100K), les doublons représentent typiquement 2 à 5 % du corpus et peuvent biaiser les distributions TF-IDF et les centroïdes.

**Asymétrie structurelle citoyens/professionnels** : les questions posées aux deux publics ne sont pas identiques, ce qui induit des divergences Chi² "structurelles" (un groupe sémantique n'existe que dans les réponses citoyens ou pros) distinctes des divergences "d'opinion". La fiche thématique distingue ces deux types, mais l'analyse statistique ne les sépare pas automatiquement.

**Pas de pondération démographique** : les contributions ne sont pas pondérées par des variables sociodémographiques (âge, territoire, CSP). Le corpus surreprésente potentiellement certains profils (urbains, connectés, engagés).

### 8.3 Améliorations possibles

| Amélioration | Complexité | Bénéfice attendu |
|-------------|-----------|------------------|
| Validation humaine de la tonalité (200 vb/thème) | Moyenne | Calibration des biais du modèle, intervalle de confiance |
| Résidus standardisés de Pearson (post-hoc Chi²) | Faible | Significativité par groupe, pas seulement globale |
| Détection et déduplication des verbatims proches | Moyenne | Distributions plus fiables, centroïdes non biaisés |
| Clustering non supervisé (en complément du référentiel) | Élevée | Découverte d'enjeux non identifiés par les analystes |
| Analyse de sentiment contextuelle (par question) | Moyenne | Tonalité ajustée au cadrage de la question |
| Lemmatisation via spaCy (modèle fr_core_news_lg) | Faible | TF-IDF plus concentré, meilleur rappel terminologique |

---

## 9. Stack technique

### 9.1 Environnement

| Composant | Version / Détail |
|-----------|-----------------|
| Python | 3.14 (venv dédié) |
| OS | macOS Darwin 25.3.0 |
| Stockage | SSD externe |

### 9.2 Dépendances principales

| Bibliothèque | Usage | Justification |
|--------------|-------|---------------|
| `numpy` | Calculs vectoriels, centroïdes | Standard, performant |
| `scipy` | Test Chi² (`chi2_contingency`) | Implémentation de référence |
| `scikit-learn` | Similarité cosinus (`cosine_similarity`) | Standard, optimisé |
| `sentence-transformers` | Encodage des verbatims en vecteurs | Abstraction de haut niveau sur Hugging Face |
| `anthropic` | Client API Batch Anthropic | SDK officiel |
| `python-docx` | Génération des fiches DOCX | Standard pour la création programmatique de Word |
| `pyyaml` | Lecture de la configuration | Standard YAML |

### 9.3 Accès aux données

| Méthode | Description |
|---------|-------------|
| MCP Streamable HTTP | Accès à la base PostgreSQL via le protocole MCP (JSON-RPC sur HTTP avec Server-Sent Events), authentification Basic |
| Fichiers locaux | Référentiel et mapping en JSON, verbatims pré-extraits en JSON |
| API Anthropic Batch | Soumission et récupération des classifications de tonalité |

---

## 10. Reproductibilité

### 10.1 Exécution

Pour reproduire l'analyse d'une thématique :

```bash
# 1. Activer l'environnement
source .venv/bin/activate

# 2. Exécuter le pipeline (mode exhaustif)
python -m pipeline.main --theme prevention --full-extraction

# 3. Soumettre la tonalité (nécessite ANTHROPIC_API_KEY)
ANTHROPIC_API_KEY=xxx python pipeline/run_batch_prevention.py

# 4. Compléter les étapes manquantes (Chi², enjeux depuis référentiel)
python pipeline/complete_prevention_pipeline.py
```

### 10.2 Artefacts produits

Chaque exécution produit un dossier `output/{theme}/` contenant :

```
01_extraction.json           # Métadonnées d'extraction, groupes sémantiques
02_statistics.json           # TF-IDF (500 termes) + enjeux scorés
03_cross_segment.json        # Chi² global + divergences/convergences
04_tonality_prevention.json  # Distribution de tonalité (globale, par segment, par contexte)
05_verbatim_selection.json   # 10+10 verbatims sélectionnés par MMR
chi2_raw_data.json           # Données brutes Chi² (intermédiaire)
```

### 10.3 Traçabilité

Chaque section de la fiche thématique est annotée avec sa source :
- La méthode d'analyse utilisée
- Le nombre de verbatims traités
- Les paramètres clés (seuils, modèles, λ)
- La date de génération

---

*Note méthodologique — Pipeline NLP d'analyse des consultations citoyennes*
*Version 1.0 — 12 février 2026*
