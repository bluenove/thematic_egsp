# Cartographie de la base de données bluenove/Assembl

> Analyse réalisée le 2026-02-11

## Architecture globale

La base contient **416 tables** réparties en **2 grandes familles** :

### 1. Tables `SA_*` (~259 tables) - Export aplati pour analyses

- Convention de nommage : `SA_{analysis_id}_{context_id}_{question_name}`
- Schéma uniforme de **20 colonnes** : identité participant, texte de réponse, 5 niveaux de groupes hiérarchiques, flag `is_gem`
- Ce sont des **vues matérialisées aplaties** de l'analyse sémantique, une table par question/contexte analysé

**Colonnes communes (20) :**

| Colonne | Type | Description |
|---|---|---|
| `analysis_id` | bigint | ID de l'analyse sémantique |
| `context_id` | bigint | ID du contexte (question) |
| `context_name` | varchar | Nom du contexte |
| `answer_id` | bigint | ID de la réponse |
| `participant_id` | bigint | ID du participant |
| `participant_keycloak_id` | varchar | ID Keycloak |
| `participant_anonymous_id` | varchar | ID anonymisé |
| `participant_username` | varchar | Nom d'utilisateur |
| `answer_text` | text | Texte de la réponse |
| `group_level_1_id` / `_name` | bigint / varchar | Groupe sémantique niveau 1 |
| `group_level_2_id` / `_name` | bigint / varchar | Groupe sémantique niveau 2 |
| `group_level_3_id` / `_name` | bigint / varchar | Groupe sémantique niveau 3 |
| `group_level_4_id` / `_name` | bigint / varchar | Groupe sémantique niveau 4 |
| `group_level_5_id` / `_name` | bigint / varchar | Groupe sémantique niveau 5 |
| `is_gem` | jsonb | Flag "pépite" |

### 2. Tables structurées (~157 tables) - Le coeur applicatif

Organisées en **7 domaines** :

| Domaine | Tables clés | Volume | Rôle |
|---|---|---|---|
| **`survey_*`** | `questionelement`, `answer`, `choice`, `element` | 726 questions, 1.35M réponses | Structure des questionnaires et collecte des réponses |
| **`analyse_*`** | `context`, `formatteddata`, `semanticanalysis`, `semanticgroup` | 1.44M données formatées, 1092 contextes, 1878 groupes sémantiques | Pipeline d'analyse sémantique des réponses |
| **`thread_*`** | `post`, `thematic`, `nugget`, `harvest`, `synthesis` | 18 posts | Discussions/débats (threads conversationnels) |
| **`voting_*`** | `vote`, `proposition`, `tokentype`, `userstate` | 10 propositions, 9 votes | Système de vote sur propositions |
| **`form_*`** | `thematic`, `parentthematic` | - | Structure des formulaires |
| **`core_*`** | `config`, `webhook`, `assemblversion` | - | Configuration système |
| **`view_analyse_*`** | segmentations, user_segments (~33 tables) | - | Vues pré-calculées par analyse |

---

## Domaine Survey (Questionnaires)

### Types de questions (9 types, 726 au total)

| Type | Nombre | Description |
|---|---|---|
| Single Choice | 258 | Choix unique |
| Open | 251 | Question ouverte (texte libre) |
| Multiple Choice | 115 | Choix multiples |
| Scored | 37 | Question scorée (échelle) |
| Segmentation | 34 | Segmentation (profil participant) |
| Terms | 11 | Conditions/termes |
| Sort | 9 | Tri/classement |
| Report | 6 | Rapport |
| Date | 5 | Date |

### Structure `survey_answer` (20 colonnes)

Réponse polymorphe avec champs typés :
- `value_type` : type de la valeur
- `value_text` (text), `value_str` (varchar), `value_int`, `value_float`, `value_bool`, `value_choice_id`, `value_datetime`
- `question_id` → lien vers `survey_questionelement`
- `user_id` → lien vers le participant
- `lang` / `lang_detected` / `translations` (jsonb) : support multilingue
- `file_audio`, `file_picture`, `file_attachment` : pièces jointes

---

## Domaine Analyse (Pipeline sémantique)

### Hiérarchie des contextes

```
Consultation (root_context, parent_context_id = NULL)
  └── Thématique (niveau 1, parent_context_id = root)
       └── Question (niveau 2)
            └── Sous-question / Proposition (niveau 3-4)
```

### Table `analyse_context` (1092 entrées)
- `id`, `name`, `parent_context_id`, `root_context_id`
- Arbre hiérarchique auto-référencé

### Table `analyse_formatteddata` (1.44M entrées)
- Donnée formatée pour l'analyse, liée à un `context_id` et un `participant_id`
- Champs polymorphes : `value_text`, `value_int`, `value_float`, `value_file`
- `source_data_id` → lien vers la donnée source

### Table `analyse_semanticanalysis` (1063 entrées)
- `analyse_state`, `iteration`, `metadata`
- Liée aux contextes via `analyse_semanticanalysis_contexts` (M2M)

### Table `analyse_semanticgroup` (1878 entrées)
- Groupes thématiques identifiés par l'analyse sémantique
- `name`, `language`, `semantic_analysis_id`, `parent_group_id`, `is_other`
- 4 tables de liaison vers `formatteddata` :
  - `analyse_semanticgroup_formatted_data` (affectées)
  - `analyse_semanticgroup_validated_formatted_data`
  - `analyse_semanticgroup_alternative_formatted_data`
  - `analyse_semanticgroup_refused_formatted_data`

### Table `analyse_formatteddataembeddings`
- Embeddings vectoriels (jsonb) pour recherche sémantique
- Champs : `id`, `embeddings`, `text`

### Table `context_insights`
- Synthèses/insights générés par contexte
- `insights` (text), `snapshot` (jsonb), `semantic_analysis_id`

### Table `analyse_injectionlog`
- Traçabilité de l'import de données
- `schema_type` : "answer" ou "participant"
- Compteurs : `total_rows`, `processed_rows`, `created_*`

---

## Domaine Thread (Discussions)

### Table `thread_post` (18 entrées)
- `title`, `content`, `thematic_id`, `user_id`
- Arborescence : `parent_post_id`, `absolute_parent_id`
- Métriques d'engagement : `count_reactions_like`, `count_reactions_dislike`, `count_reactions_clap`, `count_reactions_insightful`, `count_reactions_sceptical`
- Scores calculés : `calculated_score`, `calculated_magnitude`, `calculated_discussion_controversy`
- Support multilingue : `base_language`, `translations` (jsonb)
- Modération : `status`, `status_reason`, `status_by_id`

### Tables associées
- `thread_thematic` / `thread_parentthematic` : organisation thématique
- `thread_nugget` / `thread_nuggetprocess` : extraction de pépites
- `thread_harvest` / `thread_harvesttag` / `thread_harvesttaxonomy` : récolte structurée
- `thread_synthesis` / `thread_synthesisitem` : synthèses
- `thread_reaction` : réactions détaillées
- `thread_segmentation` / `thread_segmentationvalue` : segmentation des participants

---

## Domaine Voting

### Structure
- `voting_proposition` → propositions soumises au vote
- `voting_vote` → votes avec `token_type_id` (type de jeton) et `proposition_id`
- `voting_tokentype` → types de jetons/tokens
- `voting_userstate` → état de l'utilisateur (propositions favorites, écartées, tags vus)
- `voting_thematic` / `voting_tag` : organisation thématique et tags

---

## Consultations réelles identifiées

| Consultation | ID | Contextes | Profondeur max |
|---|---|---|---|
| CCAS - clause de revoyure | 250 | 328 | 3 niveaux |
| test sante | 13215 | 96 | 3 niveaux |
| Parlons one test | 5037 | 64 | 3 niveaux |
| Consultation 5 - Parlons enfance ! | 7241 | 59 | 2 niveaux |
| Aux maths citoyennes, citoyens ! | 1 | 57 | 3 niveaux |
| États généraux de la Santé et de la Protection sociale | 10963 | 48 | 3 niveaux |
| Consultation PO et partenaires | 11016 | 35 | 2 niveaux |

### Top questions par volume de réponses

| Context ID | Question | Réponses |
|---|---|---|
| 44 | Parmi les situations suivantes, lesquelles vous amènent le plus souvent à utiliser les mathématiques au quotidien ? | 123 769 |
| 3 | À l'évocation du mot "mathématiques", quels sont les 3 mots qui vous viennent à l'esprit ? | 85 296 |
| 46 | Comment l'apprentissage des mathématiques en France peut-il devenir plus accessible ? | 85 028 |
| 48 | Parmi les dispositifs suivants, quels sont les 3 les plus intéressants pour apprendre les mathématiques ? | 74 062 |
| 5 | À votre avis, pourquoi les mathématiques provoquent souvent de fortes émotions et réactions ? | 60 250 |

---

## Sous-agents proposés

### 1. Agent Discovery / Catalogue des Consultations

> *"Quelles consultations existent ? Quelles questions contiennent-elles ?"*

- Parcourt `analyse_context` (arbre hiérarchique via `parent_context_id` / `root_context_id`)
- Liste les consultations racines, leurs thématiques, et les questions feuilles
- Identifie le type de chaque question (`survey_questionelement.kind`)
- Fournit les volumétries (nombre de réponses par contexte via `analyse_formatteddata`)

### 2. Agent Réponses / Extraction de données

> *"Donne-moi les réponses à telle question"*

- Interroge `analyse_formatteddata` par `context_id` (questions ouvertes : `value_text`, scorées : `value_int`/`value_float`)
- Ou les `survey_answer` directement (avec `value_type` polymorphe)
- Sait router vers la bonne table `SA_*` quand un export aplati existe
- Gère la pagination sur les gros volumes (>100k réponses)

### 3. Agent Analyse Sémantique

> *"Quels sont les groupes sémantiques identifiés pour cette question ?"*

- Navigue le pipeline : `analyse_semanticanalysis` → `analyse_semanticanalysis_contexts` → `analyse_semanticgroup`
- Récupère les groupes sémantiques et leurs réponses associées (`semanticgroup_formatted_data`)
- Distingue groupes validés / alternatifs / refusés (3 tables de liaison)
- Expose les mots-clés (`analyse_semantickeyword`)
- Fournit les `context_insights` (synthèses générées)

### 4. Agent Participants / Segmentation

> *"Qui a répondu ? Quels profils démographiques ?"*

- Interroge `analyse_participantprofile` (122k profils) et ses segmentations
- Croise avec `analyse_segmentationcategory` pour les données démographiques (genre, âge, CSP, département...)
- Utilise les `view_analyse_user_segmentations_*` et `view_analyse_user_segments_*` pré-calculées
- Permet le filtrage croisé : réponses d'un segment donné à une question donnée

### 5. Agent Threads / Discussions

> *"Que s'est-il dit dans les discussions ?"*

- Parcourt `thread_post` (arborescence `parent_post_id` / `absolute_parent_id`)
- Accède aux thématiques (`thread_thematic`), réactions (like, dislike, clap, insightful, sceptical)
- Récupère les nuggets (`thread_nugget`), harvests et synthèses
- Exploite les scores calculés (`calculated_score`, `calculated_discussion_controversy`)

### 6. Agent Voting

> *"Quels votes sur quelles propositions ?"*

- Interroge `voting_proposition` → `voting_vote` avec `token_type_id`
- Accède à l'état utilisateur (`voting_userstate` : favoris, écartés)
- Organise par thématiques et tags

### 7. Agent Cross-Question / Corrélation

> *"Y a-t-il des liens entre les réponses à différentes questions ?"*

- Agent transversal qui croise les données de plusieurs contextes via le `participant_id` commun
- Utilise les tables `SA_*` (croisement participant/groupe) ou `analyse_formatteddata`
- Peut exploiter les embeddings (`analyse_formatteddataembeddings`) pour la similarité sémantique

---

## Orchestration suggérée

```
Utilisateur
    │
    ▼
[Agent Router] ── interprète la question en langage naturel
    │
    ├──► Agent 1 (Discovery)     → "Quelles questions ?"
    ├──► Agent 2 (Réponses)      → "Montre-moi les réponses"
    ├──► Agent 3 (Sémantique)    → "Quels thèmes émergent ?"
    ├──► Agent 4 (Participants)  → "Quel profil de répondants ?"
    ├──► Agent 5 (Threads)       → "Que disent les discussions ?"
    ├──► Agent 6 (Voting)        → "Quels votes ?"
    └──► Agent 7 (Corrélation)   → "Croise ces deux questions"
```

---

## Volumétrie résumée

| Entité | Volume |
|---|---|
| Tables totales | 416 |
| Tables SA_* (exports aplatis) | ~259 |
| Tables structurées | ~157 |
| Réponses survey (`survey_answer`) | 1 350 237 |
| Données formatées (`analyse_formatteddata`) | 1 435 747 |
| Profils participants | 122 990 |
| Groupes sémantiques | 1 878 |
| Contextes (questions/thématiques) | 1 092 |
| Analyses sémantiques | 1 063 |
| Questions survey | 726 |
| Conversations d'analyse | 15 |
| Posts de discussion | 18 |
| Propositions de vote | 10 |
