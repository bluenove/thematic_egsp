# Recherche : NLP applique a l'analyse de consultations citoyennes

## Etat de l'art et recommandations pour le projet "Etats Generaux de la Sante et de la Protection Sociale"

**Date :** 11 fevrier 2026
**Contexte :** Analyse de ~90 000 verbatims en francais issus d'une consultation citoyenne
**Objectif :** Produire des fiches thematiques (enjeux, consensus, dissensus, focus par publics, verbatims representatifs, solutions)

---

## Table des matieres

1. [Synthese executive](#1-synthese-executive)
2. [Etat de l'art academique (2023-2026)](#2-etat-de-lart-academique-2023-2026)
3. [Modeles NLP pour le francais : tableau comparatif](#3-modeles-nlp-pour-le-francais--tableau-comparatif)
4. [Topic modeling pour corpus de grande taille](#4-topic-modeling-pour-corpus-de-grande-taille)
5. [Detection de consensus et dissensus](#5-detection-de-consensus-et-dissensus)
6. [Selection de verbatims representatifs](#6-selection-de-verbatims-representatifs)
7. [Analyse de sentiment en francais](#7-analyse-de-sentiment-en-francais)
8. [Resume automatique de contributions citoyennes](#8-resume-automatique-de-contributions-citoyennes)
9. [Extraction d'arguments et de propositions (Argument Mining)](#9-extraction-darguments-et-de-propositions-argument-mining)
10. [Outils et plateformes civic tech](#10-outils-et-plateformes-civic-tech)
11. [Retours d'experience et case studies](#11-retours-dexperience-et-case-studies)
12. [Limites des approches automatiques](#12-limites-des-approches-automatiques)
13. [Applications concretes a notre pipeline](#13-applications-concretes-a-notre-pipeline)
14. [References bibliographiques](#14-references-bibliographiques)

---

## 1. Synthese executive

Le domaine du NLP applique aux consultations citoyennes connait une acceleration majeure depuis 2023, portee par trois tendances convergentes :

1. **Les LLM (Large Language Models) transforment l'analyse deliberative.** Des travaux recents (Revel & Penigaud, 2025 ; Poole-Dayan, MIT Media Lab, 2025) montrent que les LLM peuvent identifier des zones de consensus/dissensus dans des corpus ouverts, synthetiser des contributions citoyennes, et meme servir de "reflecteurs IA" pour accelerer la deliberation collective.

2. **Les modeles d'embeddings multilingues et les outils de topic modeling comme BERTopic rendent l'analyse thematique a grande echelle plus accessible.** Le benchmark MTEB-French (2024) offre desormais un cadre d'evaluation rigoureux pour les modeles d'embeddings en francais. BERTopic, avec son pipeline modulaire (sentence-transformers + UMAP + HDBSCAN + c-TF-IDF), est devenu l'outil de reference pour le topic modeling sur des corpus de cette taille.

3. **L'ecosysteme francais est particulierement riche.** CamemBERT 2.0 (novembre 2024) apporte des ameliorations significatives avec l'architecture DeBERTaV3, tandis que les acteurs civic tech francais (bluenove/Assembl, Make.org, Cap Collectif) ont developpe des methodologies hybrides IA + expertise humaine eprouvees sur des consultations a tres grande echelle (Grand Debat National 2019 : ~2 millions de contributions).

**Recommandation principale :** Adopter une approche hybride combinant (a) BERTopic avec embeddings multilingual-e5-large pour le clustering semantique, (b) des LLM (GPT-4o / Claude) pour la synthese, la detection de consensus/dissensus et la generation de fiches, et (c) une validation humaine systematique des resultats automatiques.

---

## 2. Etat de l'art academique (2023-2026)

### 2.1 Revues de litterature majeures

**Grimme et al. (2023) - "Making Sense of Citizens' Input through AI"**
- Revue publiee dans *Digital Government: Research and Practice* (ACM)
- Analyse systematique des methodes computationnelles pour evaluer les contributions citoyennes dans les processus participatifs
- Identifie trois taches generiques beneficiant du NLP : (1) regroupement thematique, (2) detection d'arguments, (3) detection d'opinions
- Constat : des defis importants subsistent avant que ces approches puissent offrir un support fiable en pratique
- Source : [ACM Digital Library](https://dl.acm.org/doi/10.1145/3603254)

**Survey HYBRIDS (2025) - "Technical report on the state of the art of NLP"**
- Rapport technique du projet europeen HYBRIDS (Marie Sklodowska-Curie Doctoral Network)
- Identifie 31 taches dans 5 sous-categories pouvant etre resolues par le NLP pour ameliorer la deliberation en ligne
- Recense 16 outils logiciels integrant deja du NLP pour ameliorer les discussions en ligne
- Source : [HYBRIDS Project](https://hybridsproject.eu/wp-content/uploads/2025/02/D2.1-Technical-report-on-the-state-of-the-art-of-NLP_v1.pdf)

**Survey arxiv (2025) - "NLP to Enhance Deliberation in Political Online Discussions"**
- Survey la plus complete et recente sur le sujet
- Cartographie des methodes NLP applicables a la deliberation politique en ligne
- Source : [arXiv:2506.02533](https://arxiv.org/abs/2506.02533)

### 2.2 Travaux fondateurs recents

| Annee | Auteurs / Equipe | Contribution | Source |
|-------|-----------------|-------------|--------|
| 2025 | Revel & Penigaud | "AI-Enhanced Deliberative Democracy" -- introduit le concept d'AI Reflectors pour identifier consensus/dissensus | [arXiv:2503.05830](https://arxiv.org/abs/2503.05830) |
| 2025 | Poole-Dayan (MIT Media Lab) | Framework LLM pour analyser l'evolution des idees et dynamiques de vote dans les assemblees deliberatives | [MIT Media Lab](https://www.media.mit.edu/publications/from-dialogue-to-decision-an-llm-powered-framework-deliberative-assemblies/) |
| 2025 | Royal Society | LLMs as agents for augmented democracy -- les LLM fine-tunes capturent les nuances des preferences citoyennes au-dela des lignes partisanes | [Royal Society](https://royalsocietypublishing.org/doi/10.1098/rsta.2024.0100) |
| 2024 | Behrendt et al. | AQuA -- Score composite de qualite deliberative calcule par LLM (20 indices deliberatifs) | [ACL Anthology](https://aclanthology.org/2024.delite-1.1/) |
| 2024 | Equipe Brasil Participativo | Pipeline BERTopic avec seed words et validation LLM pour classifier les propositions citoyennes a grande echelle | [QuantumZeitgeist](https://quantumzeitgeist.com/semantic-clustering-civic-proposals-enables-actionable-data-citizen/) |
| 2025 | OCDE | Rapport "Tackling civic participation challenges with emerging technologies" | [OECD](https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/04/tackling-civic-participation-challenges-with-emerging-technologies_bbe2a7f5/ec2ca9a2-en.pdf) |
| 2024 | Antoun et al. | CamemBERT 2.0 -- mise a jour majeure des modeles de langue francais | [arXiv:2411.08868](https://arxiv.org/abs/2411.08868) |
| 2024 | Ciancone et al. | MTEB-French -- premier benchmark massif d'embeddings de phrases en francais | [arXiv:2405.20468](https://arxiv.org/abs/2405.20468) |

### 2.3 Rapport OCDE (2025)

L'OCDE a publie en avril 2025 un rapport sur l'utilisation des technologies emergentes pour la participation civique. Points cles :
- L'IA peut augmenter la participation et amplifier la deliberation
- L'IA peut aider les citoyens a atteindre un consensus dans les grandes conversations en ligne tout en maintenant la qualite des echanges
- Les plateformes comme Decidim sont citees comme bonnes pratiques en matiere de transparence et de gouvernance
- Source : [OECD](https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/04/tackling-civic-participation-challenges-with-emerging-technologies_bbe2a7f5/ec2ca9a2-en.pdf)

---

## 3. Modeles NLP pour le francais : tableau comparatif

### 3.1 Modeles de type encoder (classification, NER, embeddings)

| Modele | Architecture | Taille | Donnees d'entrainement | Forces | Faiblesses | Recommandation |
|--------|-------------|--------|----------------------|--------|-----------|----------------|
| **CamemBERT 2.0 (CamemBERTav2)** | DeBERTaV3 (RTD) | base (~110M) | 275B tokens (x9 vs original) | Meilleur modele francais generaliste ; F1 NER +5pts vs v1 ; tokenizer ameliore | Pas encore autant de modeles fine-tunes disponibles | **Recommande** pour classification, NER |
| **CamemBERT 2.0 (CamemBERTv2)** | RoBERTa (MLM) | base (~110M) | 275B tokens | Tres bonne performance ; compatibilite avec ecosysteme RoBERTa | Legerement inferieur a CamemBERTav2 | Alternative solide |
| **CamemBERT (original)** | RoBERTa (MLM) | base / large | 138GB CCNet | Ecosysteme mature ; nombreux fine-tunes disponibles | Donnees moins recentes (pre-2019) ; tokenizer ancien | Legacy, migrer vers v2 |
| **FlauBERT** | BERT (MLM) | base / large | 71GB texte francais | Competitive en biomedical ; bonne performance generale | Moins de support communautaire que CamemBERT | Specifique si domaine medical |
| **CamemBERTa** | DeBERTaV3 (RTD) | base | Dataset intermediaire | Efficace en termes de donnees ; bonne data-efficiency | Moins de donnees que CamemBERT 2.0 | Data-efficient alternative |
| **mBERT** | BERT (MLM) | base (~110M) | 104 langues Wikipedia | Multilingue natif | Sous-performant vs modeles monolingues | Non recommande si uniquement francais |
| **XLM-RoBERTa** | RoBERTa (MLM) | base / large | 2.5TB, 100 langues | Excellente performance cross-lingue ; F1 90.3% sentiment | Large = ressources significatives | Recommande si besoin multilingue |

### 3.2 Modeles d'embeddings (pour clustering et recherche semantique)

| Modele | Dimensions | Langues | Performance MTEB-FR | Cas d'usage |
|--------|-----------|---------|--------------------|-----------|
| **multilingual-e5-large** | 1024 | 100+ | Top performer | **Recommande** pour clustering BERTopic et recherche semantique |
| **paraphrase-multilingual-MiniLM-L12-v2** | 384 | 50+ | Bon rapport qualite/taille | Default BERTopic multilingue ; bon compromis |
| **all-MiniLM-L6-v2** | 384 | EN principalement | N/A francais | Non recommande pour le francais |
| **text-embedding-3-large** (OpenAI) | 3072 | Multilingue | Excellent | API payante ; tres bonne qualite |
| **voyage-3** (Voyage AI) | 1024 | Multilingue | Excellent | API payante ; performant en francais |

**Benchmark MTEB-French** (Ciancone et al., 2024) : Premier benchmark massif pour les embeddings de phrases en francais, 15 datasets existants + 3 nouveaux, couvrant 8 categories de taches. 51 modeles compares. Conclusion : forte correlation entre performance, taille du modele, technique d'entrainement et utilisation de donnees multilingues.

Source : [arXiv:2405.20468](https://arxiv.org/abs/2405.20468)

### 3.3 LLM generatifs pour le francais

| Modele | Taille | Forces pour le francais | Cas d'usage |
|--------|--------|------------------------|-------------|
| **GPT-4o / GPT-4.5** (OpenAI) | N/A (API) | Excellent en francais ; synthese, classification zero-shot | Synthese de fiches, detection consensus |
| **Claude 3.5 / Claude 4** (Anthropic) | N/A (API) | Tres bon en francais ; contexte long (200K tokens) | Analyse de longs documents, syntheses |
| **Mistral Large** (Mistral AI) | MoE | Natif francais ; tres competitif | Alternative souveraine europeenne |
| **CroissantLLM** | 1.3B | Bilingue FR/EN natif ; ratio 1:1 pre-entrainement | Inferance locale ; taches simples |
| **Llama 3.1/3.2** (Meta) | 8B-405B | Bon multilingue ; open-source | Fine-tuning local si necessaire |

---

## 4. Topic modeling pour corpus de grande taille

### 4.1 BERTopic : la reference actuelle

BERTopic (Grootendorst, 2022) est devenu l'outil de reference pour le topic modeling base sur les transformers. Son pipeline modulaire est particulierement adapte aux corpus de consultations citoyennes :

**Pipeline standard :**
```
Textes --> Embeddings (sentence-transformers) --> Reduction de dimension (UMAP) --> Clustering (HDBSCAN) --> Representation (c-TF-IDF) --> [Optionnel] Affinage LLM
```

**Avantages pour 90K verbatims :**
- **Modularite :** Chaque etape peut etre remplacee (ex: swapper UMAP pour PCA, HDBSCAN pour K-Means)
- **Scalabilite :** Fonctionne bien sur des corpus de cette taille
- **Topics hierarchiques :** Supporte nativement la fusion hierarchique de topics
- **Semi-supervise :** Possibilite d'utiliser des "seed words" pour guider le clustering vers une taxonomie institutionnelle (approche validee sur Brasil Participativo, 2024)
- **Representation LLM :** Les labels de topics peuvent etre generes/valides par un LLM
- **Outliers :** HDBSCAN identifie naturellement les outliers (documents non assignes), evitant le forcage dans des clusters inappropries

**Configuration recommandee pour le francais :**
```python
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from umap import UMAP
from hdbscan import HDBSCAN

# Embeddings francais de haute qualite
embedding_model = SentenceTransformer("intfloat/multilingual-e5-large")

# UMAP avec parametres adaptes aux grands corpus
umap_model = UMAP(n_neighbors=15, n_components=10, min_dist=0.0, metric='cosine')

# HDBSCAN adapte
hdbscan_model = HDBSCAN(min_cluster_size=50, min_samples=10, prediction_data=True)

topic_model = BERTopic(
    embedding_model=embedding_model,
    umap_model=umap_model,
    hdbscan_model=hdbscan_model,
    nr_topics="auto",  # ou un nombre cible
    top_n_words=15,
    verbose=True
)
```

### 4.2 Comparaison des methodes de topic modeling

| Methode | Type | Forces | Faiblesses | Adapte 90K docs ? |
|---------|------|--------|-----------|-------------------|
| **BERTopic** | Neural / clustering | Semantique riche ; hierarchique ; modulaire | Necessite GPU pour embeddings | **Oui (recommande)** |
| **Top2Vec** | Neural / clustering | Automatique (pas d'hyperparametre nb topics) | Moins modulaire que BERTopic | Oui |
| **LDA** (Latent Dirichlet Allocation) | Probabiliste | Bien compris theoriquement ; rapide | Bag-of-words ; ne capture pas la semantique | Oui mais qualite moindre |
| **NMF** (Non-negative Matrix Factorization) | Algebrique | Rapide ; resultats interpretables | Bag-of-words | Oui mais qualite moindre |
| **ETM** (Embedded Topic Model) | Hybride | Combine embeddings et LDA | Plus complexe a mettre en oeuvre | Oui |

**Recherche recente (2024) :** Une comparaison NMF vs LDA vs BERTopic (Annals of Computer Science, 2024) confirme la superiorite de BERTopic pour capturer des structures semantiques fines, avec l'avantage de produire des topics plus coherents et interpretables.

### 4.3 Approche recommandee : BERTopic + LLM

L'approche la plus recente et performante combine BERTopic pour le clustering initial avec un LLM pour :
1. **Nommer les topics** : Generer des labels semantiquement riches a partir des documents representatifs de chaque cluster
2. **Valider la coherence** : Verifier automatiquement que les documents d'un cluster sont semantiquement homogenes
3. **Hierarchiser** : Construire une taxonomie multi-niveaux des themes

Cette approche a ete validee sur la plateforme Brasil Participativo (2024) pour classifier automatiquement des milliers de propositions citoyennes.

---

## 5. Detection de consensus et dissensus

### 5.1 Approches dans la litterature

La detection de consensus/dissensus est un enjeu central de l'analyse des consultations. Plusieurs approches coexistent :

**A) Approche Pol.is (clustering d'opinions)**
- Utilise une matrice de votes (agree/disagree/pass) sur des statements
- PCA pour reduction dimensionnelle + K-Means pour identifier des groupes d'opinions
- Les statements approuves par tous les clusters = consensus ; ceux qui divisent = dissensus
- Limite : necessite un mecanisme de vote explicite
- Source : [Pol.is / CompDemocracy](https://compdemocracy.org/polis/)

**B) Approche AI Reflectors (Revel & Penigaud, 2025)**
- Les LLM sont utilises comme "reflecteurs" pour synthetiser les zones d'accord et de desaccord dans des corpus de textes ouverts
- Avantage : fonctionne sur du texte libre sans mecanisme de vote
- Les AI Reflectors "accordent aux citoyens un acces accelere a leurs differences et desaccords"
- Source : [arXiv:2503.05830](https://arxiv.org/abs/2503.05830)

**C) Approche par stance detection**
- Classifier la position (pour/contre/neutre) de chaque contribution par rapport a un ensemble de themes ou propositions
- Les LLM modernes sont performants en zero-shot pour la stance detection
- Limite : necessite de definir les "cibles" (propositions) au prealable
- Source : [Survey stance detection 2025](https://arxiv.org/html/2505.08464v1)

**D) Approche par clustering + analyse de variance intra/inter-clusters**
- Apres clustering thematique, analyser la dispersion des sentiments/opinions au sein de chaque cluster
- Cluster homogene en sentiment = consensus ; cluster heterogene = dissensus
- Avantage : ne necessite pas de mecanisme de vote

**E) Approche AQuA (Behrendt et al., 2024)**
- Score composite de qualite deliberative calcule a partir de 20 indices
- Utilise des modeles adapters sur LLM
- Permet d'evaluer la qualite deliberative de chaque contribution
- Code et poids open source : [GitHub AQuA](https://github.com/mabehrendt/AQuA)

### 5.2 Approche par opinion shifts (2025)

Des travaux recents (arXiv:2509.22603) proposent des methodes de "Frequency-based Discourse Modulation" pour capturer les changements d'opinion dans les discussions deliberatives. Applications pratiques en politique publique, evaluation de debats et frameworks d'aide a la decision.

### 5.3 Recommandation pour notre pipeline

Pour un corpus de 90K verbatims sans mecanisme de vote :

1. **Clustering thematique** (BERTopic) pour identifier les sujets
2. **Stance detection par LLM** : Pour chaque topic, classifier les contributions en pro/contra/neutre/proposition
3. **Analyse de la distribution** : Calculer le degre de consensus (% d'accord) et dissensus (polarisation) par topic
4. **Synthese LLM** : Generer un resume des arguments principaux de chaque camp

---

## 6. Selection de verbatims representatifs

### 6.1 Methodes principales

**A) Selection basee sur le centroide (Centroid-based)**
- Calculer le vecteur centroide de chaque cluster
- Selectionner les documents les plus proches du centroide (plus haute similarite cosinus)
- Avantage : les verbatims selectionnes sont les plus "typiques" du cluster
- Limite : peut manquer de diversite

**B) Maximal Marginal Relevance (MMR)**
- Algorithme iteratif : a chaque etape, selectionner le document qui maximise un compromis entre pertinence (proximite au centroide) et diversite (distance aux documents deja selectionnes)
- Formule : `MMR = argmax [lambda * sim(d, centroid) - (1-lambda) * max(sim(d, d_selected))]`
- Lambda controle le compromis relevance/diversite (typiquement 0.5-0.7)
- **Methode recommandee** pour selectionner des verbatims representatifs ET diversifies
- Utilisee dans BERTopic pour la diversite des representations de topics

**C) Selection par medoide**
- Selectionner le document reel le plus central (medoide) plutot que le centroide (vecteur moyen)
- Avantage : garantit que le document selectionne est un vrai verbatim
- Performance : "high-quality sentence embeddings allow the pairing of uncomplicated and efficient extractive summarization schemes such as simple medoid selection" (Vec2Summ, 2025)

**D) Selection equitable (FairExtract, 2024)**
- Utilise la decomposition en fairlets + clustering pour assurer une representation equitable des differents sous-groupes dans les verbatims selectionnes
- Pertinent si on veut des verbatims representatifs par public (professionnels de sante, patients, etc.)
- Source : [arXiv:2411.07521](https://arxiv.org/html/2411.07521)

### 6.2 Recommandation

**Pipeline recommande pour la selection de verbatims :**
1. **Embedding** de tous les verbatims avec multilingual-e5-large
2. **Clustering** avec BERTopic
3. Pour chaque cluster/theme :
   - Calculer le centroide
   - Appliquer **MMR** (lambda=0.6) pour selectionner 5-10 verbatims representatifs et diversifies
   - Si focus par public : appliquer FairExtract pour garantir la representation de chaque categorie
4. **Validation LLM** : Verifier que les verbatims selectionnes sont effectivement representatifs et lisibles

---

## 7. Analyse de sentiment en francais

### 7.1 Modeles recommandes

| Modele | Approche | Performance FR | Disponibilite |
|--------|----------|---------------|---------------|
| **distilcamembert-base-sentiment** | Fine-tune CamemBERT | ~85% accuracy | [HuggingFace](https://huggingface.co/cmarkea/distilcamembert-base-sentiment) |
| **CamemBERT 2.0 + fine-tuning** | Fine-tune sur donnees specifiques | Top performance attendue | Necessaire de fine-tuner |
| **XLM-RoBERTa (prompt-based)** | Prompt-based fine-tuning | F1 90.3% (cross-lingue) | [Nature Scientific Reports 2025](https://www.nature.com/articles/s41598-025-03559-7) |
| **GPT-4o / Claude (zero-shot)** | LLM zero-shot/few-shot | ~90%+ (estime) | API payante |
| **Baseline monolingual francais** | Divers | 97.6% accuracy (SOTA) | Selon dataset/tache |

### 7.2 Au-dela du sentiment : l'analyse de posture

Pour les consultations citoyennes, le sentiment (positif/negatif) est souvent insuffisant. Les chercheurs recommandent :
- **Stance detection** (pour/contre/neutre par rapport a un sujet)
- **Emotion detection** : categoriser en emotions plus fines (inquietude, colere, espoir, satisfaction...)
- **Intensite** : mesurer le degre de force de l'opinion exprimee

Les evaluateurs humains trouvent qu'une division en positif/negatif est insuffisante, preferant des categories emotionnelles plus nuancees (Grimme et al., 2023).

### 7.3 Recommandation

- Pour une analyse rapide : utiliser **distilcamembert-base-sentiment** ou un LLM en zero-shot
- Pour une analyse fine : fine-tuner **CamemBERT 2.0** sur un echantillon annote de la consultation
- Privilegier une grille d'analyse plus riche que positif/negatif : par exemple {proposition constructive, critique argumentee, inquietude, satisfaction, revendication, temoignage}

---

## 8. Resume automatique de contributions citoyennes

### 8.1 Approches

**A) Resume extractif**
- Selectionner les phrases/verbatims les plus representatifs (voir section 6)
- Avantage : fidelite au langage des participants
- Utilise : centroid-based, MMR, ou medoid selection

**B) Resume abstractif par LLM**
- Utiliser GPT-4o / Claude / Mistral pour generer des syntheses a partir d'un ensemble de verbatims
- Avantage : syntheses fluides et structurees
- Risque : hallucinations, biais de generalisation
- Recherche recente : les LLM presentent un "generalization bias" en resume scientifique, avec tendance a produire des conclusions plus larges que les textes sources (Royal Society Open Science, 2025)

**C) Approche hybride (recommandee)**
- Resume extractif pour selectionner les verbatims cles
- Resume abstractif par LLM pour synthetiser les themes principaux
- Ancrage (grounding) sur les verbatims originaux pour limiter les hallucinations

### 8.2 Applications gouvernementales

- Le gouvernement britannique utilise des LLM (ChatGPT, Claude, CoPilot via la plateforme Redbox) pour resumer les soumissions aux consultations publiques
- Un pipeline LLM a ete deploye pour des demandes citoyennes de remboursement dans un programme de l'UE, utilisant GPT-4o avec les memes guidelines que les evaluateurs humains
- Source : [arXiv sur le sujet](https://arxiv.org/html/2510.09674)

### 8.3 Recommandation pour les fiches thematiques

```
Pipeline de generation de fiches :
1. Clustering (BERTopic) --> identification des themes
2. Pour chaque theme :
   a. Extraction des verbatims representatifs (MMR)
   b. Classification des verbatims (proposition/critique/temoignage)
   c. Stance detection (consensus/dissensus)
   d. Generation de la synthese par LLM avec instructions structurees
   e. Validation humaine
```

---

## 9. Extraction d'arguments et de propositions (Argument Mining)

### 9.1 Etat de l'art

L'argument mining est un domaine actif avec une communaute structuree autour du workshop annuel ArgMining (ACL). Points cles :

- **Definition :** Decouvrir automatiquement les premisses, revendications et conclusions dans des textes argumentatifs
- **Taches :** Detection de claims, identification de premisses, classification de relations (support/attack), detection de stance
- **LLM et argument mining (2025) :** Un survey recent (arXiv:2506.16383) montre que les LLM sont prometteurs pour l'extraction et la classification d'arguments, mais restent en phase de developpement
- **Shared tasks recentes :** Key point analysis, validite et nouveaute des arguments, argument mining multimodal

### 9.2 Application aux consultations citoyennes

Pour extraire des propositions des verbatims, deux approches :

**A) Classification supervisee**
- Annoter un echantillon de verbatims avec des categories (probleme, solution, argument, temoignage)
- Fine-tuner CamemBERT 2.0 pour classifier automatiquement
- Avantage : reproductible et coherent
- Inconvenient : necessite un effort d'annotation initial

**B) Extraction zero-shot par LLM**
- Prompter un LLM pour extraire les propositions, problemes identifies, et arguments
- Avantage : pas besoin d'annotation ; flexible
- Inconvenient : cout API ; variabilite des resultats

**C) Approche bluenove (taxonomie)**
- bluenove identifie des "unites logiques de sens" basees sur une categorisation universelle : **problemes, solutions et arguments**
- Cette taxonomie est construite sans pointer les frequences (car les idees sont rarement repetees stricto sensu dans un debat)
- Source : [WelcomeToTheJungle - bluenove Stack](https://www.welcometothejungle.com/en/articles/btc-collective-intelligence-stack-bluenove)

### 9.3 Recommandation

Combiner les approches B et C :
1. **Definir une taxonomie** inspiree de bluenove : {probleme identifie, solution proposee, argument pour, argument contre, temoignage, revendication}
2. **Utiliser un LLM** (Claude/GPT-4o) pour classifier chaque verbatim selon cette taxonomie
3. **Valider** sur un echantillon annote manuellement
4. **Aggreger** pour produire la cartographie problemes/solutions par theme

---

## 10. Outils et plateformes civic tech

### 10.1 Panorama des plateformes

| Plateforme | Type | NLP integre | Open source | Utilisateurs notables |
|-----------|------|-------------|-------------|----------------------|
| **Decidim** | Participation citoyenne | Basique (tags, recherche) | Oui (AGPL) | Barcelone, Helsinki, Senat francais, Commission europeenne |
| **bluenove / Assembl** | Intelligence collective massive | Clustering semantique proprietaire ; 3 algorithmes | Non (proprietaire) | EDF, Engie, Decathlon, Grand Debat 2019 |
| **Make.org** | Consultation citoyenne | Clustering semantique + algorithme de vote | Non (proprietaire) | Consultations nationales France |
| **Cap Collectif** | Intelligence collective | Basique | Partiellement | Collectivites francaises |
| **Go Vocal (ex-CitizenLab)** | Engagement communautaire | NLP pour clustering, keyword map, moderation | Core open source (AGPL) | 400+ gouvernements locaux |
| **Pol.is** | Deliberation a grande echelle | PCA + K-Means sur votes | Oui | vTaiwan, UK consultations |
| **ConsultVox** | Consultation citoyenne | 12 modules engagement | Non | Collectivites, etablissements |
| **Loomio** | Decision collective | Basique | Oui | Organisations, cooperatives |

### 10.2 Focus sur les approches analytiques

**bluenove (Assembl) :**
- 3 algorithmes differents utilises a differents moments
- Algorithme de clustering semantique combinant apprentissage non supervise puis supervise
- Back-end Python, base PostgreSQL, front-end ReactJS
- Partenariat avec Inria pour la recherche en intelligence collective massive
- Source : [bluenove/Inria](https://www.actuia.com/en/news/massive-collective-intelligence-behind-the-scenes-of-the-partnership-between-bluenove-and-inria/)

**Make.org :**
- Algorithme ML pour analyser, classifier et qualifier les propositions citoyennes
- Suggestion automatique de propositions similaires et themes lies
- Algorithme d'emergence utilisant les votes citoyens pour un classement statistiquement valide
- Prise en compte des votes et des qualificatifs (favori, realiste, evident, non-sens)
- Source : [ENSAI/SFdS 2022](https://ensai.fr/prix-sfds-ensai-2022/)

**Go Vocal (ex-CitizenLab) :**
- NLP pour la "keyword map" : visualisation des concepts les plus discutes
- Detection de contenu inapproprie par NLP
- Methode de similarite : comparaison de chaque idee non-taguee avec des idees taguees manuellement
- Source : [CitizenLab Case Study](https://www.citizenlab.co/case-studies-en/youth4climate)

### 10.3 Benchmarks NLP pour le francais

| Benchmark | Taches | Nb datasets | Remarques |
|-----------|--------|-------------|-----------|
| **FLUE** (French Language Understanding Evaluation) | Classification, Paraphrase, NLI, Parsing, WSD | 5 | Equivalent francais de GLUE |
| **MTEB-French** | Embeddings : clustering, classification, retrieval, STS, etc. | 18 | Premier benchmark massif embeddings FR |
| **FrenchBench** (CroissantLLM) | Generation : resume, QA, generation de titres | Plusieurs | Evaluer les LLM generatifs en francais |
| **DrBenchmark** | NER biomedical, POS, QA, STS | 20 | Domaine biomedical francais |

---

## 11. Retours d'experience et case studies

### 11.1 Grand Debat National (France, 2019)

Le plus grand exercice de consultation citoyenne numerique en France :
- ~2 millions de contributions sur le site officiel
- 16 000 registres municipaux de doleances
- Analyse combinant IA et intelligence humaine

**Methodes NLP utilisees :**
- Word embedding avec fastText pour la vectorisation
- Clustering non supervise (5 etapes : nettoyage, vectorisation, reduction, clustering, interpretation)
- Plateforme Multivac (open source, Apache) et Spark-NLP
- Spatialisation de graphes avec Gephi
- IA a traite les donnees en environ 2 semaines
- Sources : [BL Research](https://www.research-bl.com/fr/2019/05/23/an-nlp-analysis-of-the-french-grand-debat-national-french/), [Politoscope](https://politoscope.org/2019/03/gdn-preliminaires/), [GitHub](https://github.com/Make-the-Debat-Great-Again/grand_debat_nlp)

**Resultats cles :** Pour le theme "democratie et citoyennete", le "vote blanc" etait le sujet le plus discute, suivi du vote obligatoire. Pour "fiscalite et depenses publiques", l'impot sur le revenu dominait.

**Lecons apprises :**
- La combinaison IA + humain est indispensable pour la qualite de l'analyse
- Les methodes non supervisees permettent de decouvrir des themes inattendus
- La restitution des resultats est aussi importante que l'analyse elle-meme

### 11.2 Brasil Participativo (2024)

- Plateforme de gouvernance participative bresilienne
- Pipeline BERTopic pour classifier les propositions citoyennes
- Innovation : utilisation de "seed words" extraits du vocabulaire institutionnel pour guider le clustering
- Validation automatique des topics par LLM
- Approche semi-supervisee reduisant le besoin d'intervention manuelle
- Source : [QuantumZeitgeist](https://quantumzeitgeist.com/semantic-clustering-civic-proposals-enables-actionable-data-citizen/)

### 11.3 ENSAI / Make.org (2022)

- Projet etudiant recompense par le prix SFdS-ENSAI
- Analyse de la consultation "Comment agir ensemble des maintenant pour l'environnement ?"
- Pipeline : preprocessing NLP --> reduction dimensionnelle --> classification non supervisee
- Presente aux 54es Journees de Statistique (Bruxelles, 2023)
- Source : [ENSAI](https://ensai.fr/prix-sfds-ensai-2022/)

### 11.4 Youth for Climate / CitizenLab

- Plus de 1 700 idees analysees
- Methode de similarite : chaque idee non-taguee comparee avec des idees manuellement taguees en regardant les mots similaires et le contexte
- Source : [CitizenLab Case Study](https://www.citizenlab.co/case-studies-en/youth4climate)

### 11.5 UK Government (2025)

- Utilisation de la plateforme Redbox (AWS) pour acceder aux LLM (ChatGPT, Claude, CoPilot)
- Application : redaction de discours, resume de soumissions aux consultations publiques
- Memorandum of Understanding avec Anthropic (fevrier 2025)
- Etude comparant les syntheses generees par IA vs mediateurs humains : les syntheses IA preferees dans 56% des cas, et jugees comme refletant mieux les points de vue des minorites

---

## 12. Limites des approches automatiques

### 12.1 Limites techniques identifiees dans la litterature

| Limite | Description | Impact | Mitigation |
|--------|-------------|--------|------------|
| **Nuance insuffisante du sentiment** | Division positif/negatif trop grossiere pour les consultations | Perte d'information sur la diversite des opinions | Utiliser des categories plus fines ; stance detection |
| **Interpretabilite du topic modeling** | Les topics automatiques peuvent etre difficiles a interpreter | Risque de mal-categorisation | Labels LLM + validation humaine |
| **Donnees desequilibrees** | Certains themes surrepresentes ; categories minoritaires sous-detectees | Quantification biaisee | Stratification ; surechantillonnage |
| **Donnees non structurees** | Les contributions citoyennes melangent souvent plusieurs idees dans un meme verbatim | Difficulte de classification | Segmentation prealable par phrases/arguments |
| **Biais de generalisation des LLM** | Les LLM tendent a produire des conclusions plus generales que les textes sources | Perte de specificite dans les syntheses | Ancrage sur verbatims ; verification factuelle |
| **Hallucinations** | Les LLM peuvent generer des contenus non presents dans les donnees | Risque de fausser l'analyse | Grounding ; chain-of-thought ; validation humaine |
| **Manque de benchmark specifique** | Pas de benchmark standardise pour l'analyse de consultations citoyennes en francais | Difficulte d'evaluer les performances | Creer un gold standard annote |
| **Sensibilite au prompt** | Les resultats des LLM varient selon la formulation du prompt | Reproductibilite limitee | Templates standardises ; multi-prompting |

### 12.2 Consensus de la communaute

Le consensus dans la litterature (Grimme et al., 2023 ; OCDE, 2025 ; HYBRIDS, 2025) est clair :

> **L'approche hybride "human-in-the-loop" est indispensable.** Les methodes NLP augmentent les capacites humaines mais ne les remplacent pas. L'analyse automatique doit toujours etre validee par des experts humains, en particulier pour les taches necessitant du jugement qualitatif (evaluation de la qualite deliberative, identification de propositions actionnables, interpretation des dissensus).

---

## 13. Applications concretes a notre pipeline

### 13.1 Architecture recommandee

```
                    90 000 VERBATIMS
                         |
                    [Preprocessing]
                    - Nettoyage texte
                    - Detection de langue
                    - Segmentation (si verbatims longs)
                         |
                    [Embeddings]
                    multilingual-e5-large
                    (ou text-embedding-3-large)
                         |
              +----------+----------+
              |                     |
        [Topic Modeling]     [Classification LLM]
        BERTopic               - Type : probleme/solution/
        - UMAP + HDBSCAN        argument/temoignage
        - Hierarchie de         - Sentiment/posture
          topics                - Stance par sujet
        - Labels LLM
              |                     |
              +----------+----------+
                         |
                  [Analyse par theme]
                  Pour chaque groupe semantique :
                  |
                  +-- Consensus/Dissensus
                  |   (distribution des stances)
                  |
                  +-- Verbatims representatifs
                  |   (MMR sur embeddings)
                  |
                  +-- Focus par public
                  |   (filtrage par metadata)
                  |
                  +-- Extraction propositions
                      (LLM + taxonomie)
                         |
                  [Generation de fiches]
                  LLM (Claude/GPT-4o) avec template
                  structure + grounding sur verbatims
                         |
                  [Validation humaine]
                  Relecture et ajustement
```

### 13.2 Recommandations actionnables par objectif

#### Objectif 1 : Clustering semantique hierarchique
- **Outil :** BERTopic avec multilingual-e5-large
- **Configuration :** min_cluster_size=50 pour HDBSCAN ; hierarchie a 3 niveaux (macro-theme / theme / sous-theme)
- **Enrichissement :** Seed words issus de la nomenclature sante/protection sociale pour guider le clustering
- **Validation :** Labels generes par LLM + review humain

#### Objectif 2 : Detection de consensus et dissensus
- **Methode 1 (rapide) :** Pour chaque theme, utiliser un LLM pour classifier les verbatims en {pour, contre, nuance, hors-sujet} par rapport aux enjeux identifies --> calculer les ratios
- **Methode 2 (robuste) :** Fine-tuner CamemBERT 2.0 en stance detection sur un echantillon annote
- **Indicateur :** Score de consensus = % de verbatims dans la categorie majoritaire ; Score de dissensus = entropie de la distribution

#### Objectif 3 : Selection de verbatims representatifs
- **Methode :** MMR (lambda=0.6) sur les embeddings de chaque cluster
- **Nombre :** 5-10 verbatims par theme, couvrant les differentes postures
- **Focus public :** Appliquer FairExtract en stratifiant par categorie de public

#### Objectif 4 : Analyse de sentiment / posture
- **Grille recommandee :** {proposition constructive, critique argumentee, inquietude/crainte, satisfaction, revendication, temoignage personnel, colere/frustration}
- **Implementation :** LLM zero-shot avec examples few-shot tires de la consultation

#### Objectif 5 : Extraction de propositions et solutions
- **Taxonomie :** probleme identifie | solution proposee | argument pour | argument contre | temoignage
- **Implementation :** LLM avec structured output (JSON) pour chaque verbatim
- **Aggregation :** Regroupement des solutions similaires par embedding similarity

#### Objectif 6 : Generation de fiches thematiques
- **Template structure :**
  ```
  # [Nom du theme]
  ## Synthese
  [Resume LLM ancre sur les donnees]
  ## Enjeux identifies
  [Liste des problemes extraits]
  ## Consensus
  [Points d'accord + verbatims illustratifs]
  ## Dissensus
  [Points de desaccord + arguments des deux camps]
  ## Propositions et solutions
  [Solutions extraites, classees par support]
  ## Focus par public
  [Analyse differenciee selon les categories]
  ## Verbatims representatifs
  [Selection MMR avec metadata]
  ```
- **Methode :** LLM avec prompt structure + grounding explicite sur les verbatims et statistiques

### 13.3 Stack technique recommande

| Composant | Outil recommande | Alternative |
|-----------|-----------------|-------------|
| Embeddings | `intfloat/multilingual-e5-large` | `text-embedding-3-large` (OpenAI) |
| Topic modeling | BERTopic 0.16+ | Top2Vec |
| Classification fine | CamemBERT 2.0 (fine-tune) | XLM-RoBERTa |
| Sentiment/stance | LLM zero-shot (Claude/GPT-4o) | distilcamembert-base-sentiment |
| Generation/synthese | Claude (contexte long) ou GPT-4o | Mistral Large |
| Orchestration | Python (pandas, scikit-learn) | - |
| Base de donnees | PostgreSQL | - |
| Visualisation | Plotly, Streamlit | Gephi pour graphes |

### 13.4 Estimation des couts et performances

Pour 90 000 verbatims (estimation) :
- **Embeddings :** ~2-4h sur GPU (ou ~$5-15 via API OpenAI)
- **BERTopic :** ~30min-1h apres embeddings (CPU suffisant)
- **Classification LLM :** ~$200-500 via API (selon modele et longueur des verbatims)
- **Generation de fiches :** ~$50-100 pour ~50 fiches thematiques
- **Temps total pipeline automatique :** ~1-2 jours
- **Validation humaine :** ~3-5 jours supplementaires (selon nombre d'analystes)

---

## 14. References bibliographiques

### Articles academiques

1. Grimme, C., et al. (2023). "Making Sense of Citizens' Input through Artificial Intelligence: A Review of Methods for Computational Text Analysis to Support the Evaluation of Contributions in Public Participation." *Digital Government: Research and Practice*, ACM. [Lien](https://dl.acm.org/doi/10.1145/3603254)

2. Revel, M. & Penigaud, T. (2025). "AI-Enhanced Deliberative Democracy and the Future of the Collective Will." *arXiv:2503.05830*. [Lien](https://arxiv.org/abs/2503.05830)

3. Poole-Dayan, E. (2025). "From Dialogue to Decision: An LLM-Powered Framework for Analyzing Collective Idea Evolution and Voting Dynamics in Deliberative Assemblies." MIT Media Lab. [Lien](https://www.media.mit.edu/publications/from-dialogue-to-decision-an-llm-powered-framework-deliberative-assemblies/)

4. Behrendt, M., et al. (2024). "AQuA -- Combining Experts' and Non-Experts' Views To Assess Deliberation Quality in Online Discussions Using LLMs." *DELITE Workshop @ LREC-COLING 2024*. [Lien](https://aclanthology.org/2024.delite-1.1/)

5. Antoun, W., et al. (2024). "CamemBERT 2.0: A Smarter French Language Model Aged to Perfection." *arXiv:2411.08868*. [Lien](https://arxiv.org/abs/2411.08868)

6. Ciancone, A., et al. (2024). "MTEB-French: Resources for French Sentence Embedding Evaluation and Analysis." *arXiv:2405.20468*. [Lien](https://arxiv.org/abs/2405.20468)

7. Faysse, M., et al. (2024). "CroissantLLM: A Truly Bilingual French-English Language Model." *arXiv:2402.00786*. [Lien](https://arxiv.org/abs/2402.00786)

8. Grootendorst, M. (2022). "BERTopic: Neural topic modeling with a class-based TF-IDF procedure." *arXiv:2203.05794*. [Lien](https://maartengr.github.io/BERTopic/)

9. Survey (2025). "Natural Language Processing to Enhance Deliberation in Political Online Discussions: A Survey." *arXiv:2506.02533*. [Lien](https://arxiv.org/abs/2506.02533)

10. Survey LLM Argument Mining (2025). "Large Language Models in Argument Mining: A Survey." *arXiv:2506.16383*. [Lien](https://arxiv.org/html/2506.16383v3)

11. LLMs for Augmented Democracy (2025). *Philosophical Transactions of the Royal Society A*. [Lien](https://royalsocietypublishing.org/doi/10.1098/rsta.2024.0100)

12. Nature Scientific Reports (2025). "Prompt-based fine-tuning with multilingual transformers for language-independent sentiment analysis." [Lien](https://www.nature.com/articles/s41598-025-03559-7)

13. Survey Stance Detection LLM (2025). "Large Language Models Meet Stance Detection." *arXiv:2505.08464*. [Lien](https://arxiv.org/html/2505.08464v1)

### Rapports et ressources institutionnelles

14. OCDE (2025). "Tackling civic participation challenges with emerging technologies." [Lien](https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/04/tackling-civic-participation-challenges-with-emerging-technologies_bbe2a7f5/ec2ca9a2-en.pdf)

15. HYBRIDS Project (2025). "Technical report on the state of the art of NLP and AI." [Lien](https://hybridsproject.eu/wp-content/uploads/2025/02/D2.1-Technical-report-on-the-state-of-the-art-of-NLP_v1.pdf)

16. European Commission / DIGIT (2022). "Natural Language Processing for Public Services." [Lien](https://interoperable-europe.ec.europa.eu/sites/default/files/document/2022-03/D02.01_Natural%20Language%20Processing%20for%20Public%20Services_0.pdf)

### Ressources techniques

17. BERTopic Documentation. [Lien](https://maartengr.github.io/BERTopic/)
18. Sentence-Transformers. [Lien](https://www.sbert.net/)
19. CamemBERT 2.0 sur HuggingFace. [Lien](https://huggingface.co/papers/2411.08868)
20. FLUE Benchmark. [Lien](https://huggingface.co/datasets/flue)
21. AQuA GitHub. [Lien](https://github.com/mabehrendt/AQuA)
22. Pol.is. [Lien](https://compdemocracy.org/polis/)
23. Decidim. [Lien](https://decidim.org/)
24. Go Vocal (ex-CitizenLab) GitHub. [Lien](https://github.com/CitizenLabDotCo/citizenlab)
25. french-nlp Awesome List. [Lien](https://github.com/french-ai/french-nlp)

### Case studies

26. Grand Debat National -- Analyse NLP. [BL Research](https://www.research-bl.com/fr/2019/05/23/an-nlp-analysis-of-the-french-grand-debat-national-french/) | [Politoscope](https://politoscope.org/2019/03/gdn-preliminaires/) | [GitHub](https://github.com/Make-the-Debat-Great-Again/grand_debat_nlp)

27. ENSAI/Make.org (2022). "Analyse d'une consultation citoyenne par NLP." [Lien](https://ensai.fr/prix-sfds-ensai-2022/)

28. Brasil Participativo (2024). "Semantic Clustering Of Civic Proposals Enables Actionable Data." [Lien](https://quantumzeitgeist.com/semantic-clustering-civic-proposals-enables-actionable-data-citizen/)

29. bluenove/Inria. "Massive collective intelligence partnership." [Lien](https://www.actuia.com/en/news/massive-collective-intelligence-behind-the-scenes-of-the-partnership-between-bluenove-and-inria/)

30. bluenove Stack. "A Stack to Build Collective Intelligence Technology." [Lien](https://www.welcometothejungle.com/en/articles/btc-collective-intelligence-stack-bluenove)

---

*Rapport compile le 11 fevrier 2026. Sources verifiees via recherche web. Certaines references recentes (2025-2026) peuvent avoir ete mises a jour depuis la redaction de ce rapport.*
