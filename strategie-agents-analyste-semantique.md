# Stratégie de développement d'agents pour l'analyste sémantique

> Analyse stratégique - 2026-02-11
> Basée sur l'exploration de la BDD Assembl (416 tables, 1.4M+ verbatims)

---

## 1. Contexte métier

### Le processus d'analyse sémantique chez bluenove

```
ENQUÊTE (Survey)
  │
  ├── Question ouverte ──► Verbatims (réponses textuelles)
  ├── Question fermée ───► Choix (unique/multiple)
  ├── Question scorée ───► Valeurs numériques
  └── Question de tri ───► Classements
         │
         ▼
ANALYSE SÉMANTIQUE (par question ouverte)
  │
  ├── Référentiel = hiérarchie de groupes sémantiques
  │     ├── Thématique racine (parent_group_id = NULL)
  │     │    ├── Sous-thématique (profondeur 1)
  │     │    │    └── Sous-sous-thématique (profondeur 2)
  │     │    └── ...
  │     └── Groupe "Autre" (is_other = true) ← verbatims non classifiés
  │
  └── Classification des verbatims
        ├── formatted_data ────────► assignation initiale (270k)
        ├── validated_formatted_data ► validé par l'analyste (173k)
        ├── alternative_formatted_data ► proposition alternative (153k)
        └── refused_formatted_data ──► refusé par l'analyste (4k)
```

### Le problème central

Pour chaque analyse sémantique, une proportion significative de verbatims reste dans le groupe **"Autre"** (non classifiés) :

| Analyse | Classifiés | Dans "Autre" | % Autre |
|---|---|---|---|
| SA #7 (souvenirs école) | 55 712 | 2 641 | **4.5%** |
| SA #5 (émotions maths) | 33 186 | 22 227 | **40.1%** |
| SA #16 | 10 722 | 8 143 | **43.2%** |
| SA #15 (rêve maths) | 31 186 | 2 454 | **7.3%** |
| SA #17 | 8 182 | 1 976 | **19.4%** |

**Certaines analyses ont jusqu'à 43% de verbatims non classifiés.** C'est le levier principal d'amélioration.

### Ce que veut l'analyste sémantique

1. **Explorer** : Quelle enquête ? Quelles questions ? Combien de réponses ?
2. **Lire** : Accéder aux verbatims d'une question, filtrés par segment
3. **Comprendre** : Voir le référentiel (arbre thématique) et la répartition
4. **Classifier** : Assigner les verbatims "Autre" aux bons groupes sémantiques
5. **Qualifier** : Valider ou refuser les assignations proposées

---

## 2. Architecture des agents proposée

### Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────┐
│                    AGENT ORCHESTRATEUR                       │
│         (Routing en langage naturel + mémoire)              │
└──────────┬──────────┬──────────┬──────────┬─────────────────┘
           │          │          │          │
     ┌─────▼──┐ ┌────▼───┐ ┌───▼────┐ ┌───▼──────────────┐
     │ Agent  │ │ Agent  │ │ Agent  │ │ Agent            │
     │ CATA-  │ │ VERBA- │ │ RÉFÉ-  │ │ CLASSIFI-        │
     │ LOGUE  │ │ TIMS   │ │ RENTIEL│ │ CATEUR           │
     └────────┘ └────────┘ └────────┘ └──────────────────┘
         │          │          │          │
         └──────────┴──────────┴──────────┘
                        │
                  ┌─────▼─────┐
                  │ PostgreSQL │
                  │  Assembl   │
                  └───────────┘
```

---

### Agent 1 : CATALOGUE (Discovery)

**Question type** : *"Quelles enquêtes existent ? Quelles questions dans l'enquête Maths ?"*

**Tables interrogées** :
- `analyse_context` (arbre hiérarchique : `parent_context_id`, `root_context_id`)
- `survey_questionelement` (type de question : `kind`)
- `analyse_formatteddata` (volumétrie par contexte)
- `analyse_semanticanalysis` + `_contexts` (analyses existantes)

**Capacités** :
1. Lister les enquêtes racines (consultations)
2. Afficher l'arbre thématique d'une enquête (thématiques → questions)
3. Pour chaque question : type, nombre de réponses, existence d'une analyse sémantique
4. Indiquer le taux de classification (% classifié vs "Autre") par analyse

**Requête SQL type** :
```sql
-- Arbre complet d'une consultation
WITH RECURSIVE ctx_tree AS (
  SELECT id, name, parent_context_id, 0 as depth
  FROM analyse_context WHERE id = :consultation_id
  UNION ALL
  SELECT c.id, c.name, c.parent_context_id, ct.depth + 1
  FROM analyse_context c JOIN ctx_tree ct ON c.parent_context_id = ct.id
)
SELECT ct.*,
  (SELECT count(*) FROM analyse_formatteddata fd WHERE fd.context_id = ct.id) as nb_reponses,
  (SELECT sa.id FROM analyse_semanticanalysis_contexts sac
   JOIN analyse_semanticanalysis sa ON sac.semanticanalysis_id = sa.id
   WHERE sac.context_id = ct.id LIMIT 1) as analyse_id
FROM ctx_tree ct ORDER BY depth, id;
```

---

### Agent 2 : VERBATIMS (Extraction & lecture)

**Question type** : *"Montre-moi les réponses à la question sur les émotions mathématiques"*

**Tables interrogées** :
- `analyse_formatteddata` (données normalisées, pivot central)
- `analyse_participantprofile` + segmentations (filtres démographiques)
- `survey_answer` (réponses brutes avec métadonnées : langue, fichiers joints)
- Tables `SA_*` (export aplati si disponible)

**Capacités** :
1. Extraire les verbatims d'un contexte donné (par `context_id`)
2. Filtrer par segment (genre, âge, CSP, département)
3. Paginer les résultats (volume jusqu'à 123k réponses)
4. Distinguer le statut de classification de chaque verbatim
5. Exporter en format tabulaire

**Logique de routage** :
```
Si l'utilisateur demande des données aplaties (avec groupes)
  → Router vers la table SA_{analysis_id}_{context_id}_*
Sinon (données brutes)
  → Router vers analyse_formatteddata WHERE context_id = X
```

---

### Agent 3 : RÉFÉRENTIEL (Exploration du cadre thématique)

**Question type** : *"Quel est le référentiel de l'analyse sur les émotions ?"*

**Tables interrogées** :
- `analyse_semanticgroup` (arbre : `parent_group_id`, `is_other`)
- `analyse_semantickeyword` (mots-clés par groupe)
- `analyse_semanticgroupratetracking` (taux de validation historique)
- `analyse_semanticgroup_formatted_data` + validated/alternative/refused

**Capacités** :
1. Afficher le référentiel sous forme d'arbre hiérarchique
2. Pour chaque groupe : nombre de verbatims, taux de validation, mots-clés
3. Identifier le groupe "Autre" et son volume
4. Comparer l'évolution du taux de classification entre itérations
5. Montrer des exemples de verbatims représentatifs par groupe

**Structure du référentiel (exemple réel, analyse #5)** :
```
Analyse #5 : "Pourquoi les maths provoquent des émotions ?"
├── Car elles nécessitent des aptitudes spécifiques (4 sous-groupes)
│   ├── Effort intellectuel (concentration, rigueur...)
│   ├── Difficiles, complexes, exigeantes
│   ├── Esprit logique / forme spécifique d'intelligence
│   └── Absence de fondations solides
├── Car elles génèrent des émotions négatives (11 sous-groupes)
├── Car elles génèrent des émotions positives (5 sous-groupes)
│   ├── Fascination et émerveillement
│   ├── Plaisir de comprendre et résoudre
│   ├── Exaltation
│   ├── Joie du bon résultat
│   └── Leur beauté
├── Car c'est une science réservée aux élites (5 sous-groupes)
├── Car l'enseignement façonne notre perception (7 sous-groupes)
├── ...
└── 🔴 Autre (is_other=true) → 22 227 verbatims non classifiés
```

---

### Agent 4 : CLASSIFICATEUR (Le coeur de la valeur ajoutée)

**Question type** : *"Classe les verbatims restants dans 'Autre' pour l'analyse #5"*

**C'est l'agent le plus stratégique.** Il utilise le référentiel existant comme base pour classifier les verbatims du groupe "Autre".

#### 4.1 Données d'entrée

| Source | Contenu | Usage |
|---|---|---|
| `analyse_semanticgroup` (is_other=false) | Groupes thématiques du référentiel | **Labels cibles** |
| `analyse_semantickeyword` | Mots-clés par groupe | **Features descriptives** |
| `analyse_semanticgroup_validated_formatted_data` | Verbatims validés par l'analyste | **Exemples de référence (gold standard)** |
| `analyse_semanticgroup_formatted_data` (is_other=true) | Verbatims dans "Autre" | **Données à classifier** |
| `analyse_formatteddataembeddings` | 284k embeddings pré-calculés | **Représentations vectorielles** |

#### 4.2 Stratégie de classification

```
PHASE 1 : Construction du modèle de référence
  │
  ├── Pour chaque groupe sémantique du référentiel :
  │   ├── Récupérer les verbatims VALIDÉS (gold standard)
  │   ├── Récupérer les mots-clés associés
  │   └── Calculer le centroïde vectoriel (via embeddings existants)
  │
  └── Résultat : un "profil" par groupe (exemples + centroïde + mots-clés)

PHASE 2 : Classification des verbatims "Autre"
  │
  ├── Pour chaque verbatim non classifié :
  │   ├── Récupérer/calculer son embedding
  │   ├── Calculer la similarité cosinus avec chaque centroïde
  │   ├── Appliquer un seuil de confiance
  │   └── Proposer le(s) groupe(s) candidat(s)
  │
  └── Résultat : proposition d'assignation avec score de confiance

PHASE 3 : Validation humaine assistée
  │
  ├── Présenter les propositions par batch
  │   ├── Haute confiance (>0.85) → validation rapide
  │   ├── Confiance moyenne (0.6-0.85) → revue avec contexte
  │   └── Basse confiance (<0.6) → potentiel nouveau groupe
  │
  └── L'analyste valide/refuse/réassigne → enrichit le gold standard
```

#### 4.3 Approche technique recommandée

**Option A : Classification par embeddings (rapide, exploite l'existant)**
- Les 284k embeddings existent déjà dans `analyse_formatteddataembeddings`
- Calcul de centroïdes par groupe → similarité cosinus
- Pas besoin d'entraîner un modèle
- Fonctionne bien si les embeddings sont de qualité

**Option B : Classification par LLM (plus précis, plus coûteux)**
- Few-shot : injecter le référentiel + exemples validés dans le prompt
- Le LLM lit le verbatim et propose le groupe le plus pertinent
- Avantage : comprend la nuance sémantique
- Inconvénient : coût API et latence sur 22k verbatims

**Option C : Hybride (recommandé)**
```
1. Pré-filtre par embeddings (top-5 groupes candidats)
2. Décision finale par LLM (choix parmi les 5 candidats)
→ Réduit le coût LLM de ~90% tout en gardant la précision
```

#### 4.4 Écriture des résultats

L'agent classificateur doit pouvoir **écrire** dans la base pour matérialiser ses propositions :
- `analyse_semanticgroup_alternative_formatted_data` → propositions de l'agent
- L'analyste les retrouve ensuite pour les valider → `validated_formatted_data`
- Ou les refuser → `refused_formatted_data`

Ce workflow s'intègre naturellement dans le pipeline existant.

---

## 3. Priorisation et roadmap

### Phase 1 : Fondations (Semaine 1-2)

| Priorité | Agent | Justification |
|---|---|---|
| P0 | **Agent Catalogue** | Prérequis : savoir naviguer dans les enquêtes et questions |
| P0 | **Agent Référentiel** | Prérequis : comprendre le cadre avant de classifier |

### Phase 2 : Lecture (Semaine 2-3)

| Priorité | Agent | Justification |
|---|---|---|
| P1 | **Agent Verbatims** | Permettre à l'analyste de lire les réponses |

### Phase 3 : Classification (Semaine 3-5)

| Priorité | Agent | Justification |
|---|---|---|
| P1 | **Agent Classificateur (embeddings)** | Quick win sur les verbatims à haute confiance |
| P2 | **Agent Classificateur (LLM hybride)** | Traiter les cas ambigus |

### Phase 4 : Enrichissement (Semaine 5+)

| Priorité | Agent | Justification |
|---|---|---|
| P2 | Agent Cross-Question | Corrélations entre questions via `participant_id` |
| P3 | Agent Insights | Génération de synthèses via `context_insights` |

---

## 4. Considérations techniques

### Accès aux données
- **Lecture** : tous les agents lisent via SQL sur PostgreSQL
- **Écriture** : seul l'Agent Classificateur écrit (dans les tables `alternative_formatted_data`)
- **Sécurité** : les agents ne modifient jamais `validated_formatted_data` (réservé à l'analyste humain)

### Performance
- Les plus grosses tables font >100k lignes par contexte → **pagination obligatoire**
- Les embeddings (284k entrées en jsonb) → envisager une **table pgvector** pour la recherche par similarité
- Les tables `SA_*` sont des raccourcis performants pour les exports aplatis

### Qualité de classification
- Le **gold standard** = `validated_formatted_data` (173k validations humaines)
- Le **taux de validation** est tracé par itération dans `analyse_semanticgroupratetracking`
- Le feedback loop : classification agent → validation analyste → enrichissement gold standard

### Format des référentiels
- Profondeur max observée : **2 niveaux** (thématique → sous-thématique)
- Taille des référentiels : de 14 à 108 groupes par analyse
- Chaque groupe a des **mots-clés** (`analyse_semantickeyword`) qui servent de descripteurs

---

## 5. Métriques de succès

| Métrique | Cible | Source |
|---|---|---|
| Taux de classification | >90% (vs 57-96% actuel) | `semanticgroupratetracking.rate` |
| Précision des propositions | >80% de validation analyste | ratio validated / (validated + refused) |
| Temps de classification | ÷5 vs classification manuelle | Mesure opérationnelle |
| Couverture | 100% des analyses avec >5% de "Autre" | Monitoring automatique |
