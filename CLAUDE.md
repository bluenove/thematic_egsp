# Projet : Pipeline NLP — États Généraux de la Santé et de la Protection Sociale

## Contexte

Analyse NLP d'une consultation publique nationale (Mutualité Française) portant sur 12 thématiques de santé et protection sociale. Le corpus total dépasse **700 000 verbatims** répartis entre citoyens et professionnels de santé, stockés dans une base PostgreSQL accessible via MCP (serveur `pg-mt`).

L'objectif est de produire pour chaque thématique une **fiche thématique** professionnelle (MD + DOCX) en 9 blocs, alimentée par un pipeline NLP en 5 étapes.

## État d'avancement (12 février 2026)

### Thématiques terminées (2/12)

| # | Thématique | Verbatims | Pipeline | Fiche | DOCX |
|---|-----------|-----------|----------|-------|------|
| 1 | **Accès aux soins** (`3_acces_soins`) | 82 488 | 5/5 steps | v3 | v3 |
| 2 | **Prévention** (`1_prevention`) | 147 392 | 5/5 steps | v1 (contenu v2) | v2 |

### Thématiques restantes (10/12)

| # | Clé mapping | Nom | Ctx citoyens | Ctx pros |
|---|------------|-----|-------------|---------|
| 3 | `5_sante_travail` | Santé au travail | 393, 394 | 404, 437 |
| 4 | `9_financement` | Financement et épargne | 362, 365, 369, 396, 397 | 404, 439, 440 |
| 5 | `7_efficience` | Efficience | 369, 396, 397 | 404, 406, 427, 429, 439, 440 |
| 6 | `10_sante_mentale` | Santé mentale | 393, 394 | 437 |
| 7 | `8_gouvernance` | Gouvernance, organisation | 369, 396, 397 | 404, 406, 439, 440 |
| 8 | `11_environnement` | Santé et environnement | 393, 397 | 437, 440 |
| 9 | `6_innovation` | Innovation | 396 | 439 |
| 10 | `12_conditions_travail_pros` | Conditions de travail (pros) | — | 404, 408, 409, 411, 412, 427, 429, 434 |
| 11 | `2_risques_prevoyance` | Risques, prévoyance, autonomie | — | 402, 403, 434 |
| 12 | `4_handicap` | Handicap | — | 402, 403, 434 |

**Note** : les thématiques 10, 11 et 12 n'ont pas de volet citoyens (questions uniquement pros). Le Chi² citoyens/pros ne s'applique pas ; adapter la fiche.

## Pipeline : procédure pour une nouvelle thématique

### Étape 1 — Extraction des verbatims

Extraire les verbatims depuis pg-mt via MCP. Adapter le script d'extraction existant :

```
# Modèle : pipeline/extract_verbatims_prevention.py
# Adapter : CONTEXT_IDS_CITOYENS, CONTEXT_IDS_PROS, CONTEXT_LABELS, OUTPUT_PATH
# Extraction par chunks de 10 000 (limite MCP)
# Produit : output/{theme}/verbatims_{theme}_complet.json
```

**Requête SQL type** :
```sql
SELECT fd.id, fd.value_text, fd.context_id
FROM analyse_formatteddata fd
WHERE fd.context_id IN ({context_ids})
  AND fd.value_text IS NOT NULL
  AND LENGTH(TRIM(fd.value_text)) >= 5
ORDER BY fd.id
LIMIT 10000 OFFSET {offset}
```

### Étape 2 — TF-IDF + Enjeux scoring

```bash
# Le step 2 du pipeline charge les verbatims et calcule :
# - TF-IDF (n-grams 1-3, min_df adaptatif, 500 termes max)
# - Scoring composite des enjeux depuis le référentiel
# Produit : output/{theme}_full/02_statistics.json
```

Le script `pipeline/run_with_mcp_data.py` peut être utilisé pour les steps 2 et 5 en mode standalone. Sinon, créer un `01_extraction.json` minimal et appeler les steps directement.

### Étape 3 — Chi² croisé citoyens vs professionnels

```
# Modèle : pipeline/extract_chi2_prevention.py + pipeline/complete_prevention_pipeline.py
# Adapter : analysis_ids du thème
# Requête SQL : jointure analyse_semanticgroup_validated_formatted_data + analyse_formatteddata + analyse_semanticgroup
# Produit : output/{theme}_full/03_cross_segment.json
```

**Important** : le Chi² nécessite des données dans les deux segments (citoyens ET pros). Pour les thématiques sans volet citoyens (conditions_travail_pros, risques_prevoyance, handicap), sauter cette étape.

### Étape 4 — Tonalité (Claude Batch API)

```bash
# Modèle : pipeline/run_batch_prevention.py
# Adapter : VERBATIMS_PATH, OUTPUT_DIR, CONTEXT_LABELS
# Limite : 100 000 requêtes par batch (découpage automatique)
# Modèle : claude-haiku-4-5-20251001
# Coût estimé : ~2-3 $ pour 150K verbatims
export ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY"  # Définie dans ~/.zshrc
```

**Post-traitement** : normaliser les labels (map de variantes), agréger par segment et par contexte. Le script gère la normalisation et la combinaison multi-batches.

### Étape 5 — Sélection de verbatims (MMR)

```
# Inclus dans le pipeline (step5_verbatim_selection.py)
# Modèle embeddings : paraphrase-multilingual-MiniLM-L12-v2 (384 dim)
# Pool : 10% des verbatims filtrés [50-500 chars]
# Sélection : 10 citoyens + 10 pros
# Lambda MMR : 0.6
# Produit : output/{theme}_full/05_verbatim_selection.json
```

### Étape 6 — Rédaction de la fiche thématique

Produire `Fiche_thematique_{Theme}.md` en 9 blocs :

1. **Définition** — Contexte et cadrage (recherche web si besoin)
2. **Analyse** — Volume, rang, tonalité (tableau croisé), TF-IDF top 10
3. **Enjeux** — Top 5 enjeux scorés avec sous-détail
4. **Consensus** — Convergences Chi² (diff < 3%)
5. **Dissensus** — Divergences Chi² (diff ≥ 3%)
6. **Focus publics** — Citoyens et pros séparément, avec tonalité par contexte
7. **Verbatims représentatifs** — 5 citoyens + 5 pros (MMR)
8. **Pistes de solution** — Structurées par levier
9. **Verbatims solutions** — 3 citoyens + 5 pros (MMR)
+ Méthodologie

Puis générer le DOCX via un script adapté de `generate_docx_prevention_v2.py`.

## Structure des fichiers

```
test1102/
├── CLAUDE.md                              ← CE FICHIER
├── Note_methodologique_pipeline_NLP.md    ← Note méthodologique complète
├── Note_methodologique_pipeline_NLP.docx
│
├── pipeline/
│   ├── pipeline_config.yaml               ← Configuration centralisée
│   ├── config.py                          ← Chargeur config + référentiel + mapping
│   ├── step1_extraction.py                ← Extraction DB
│   ├── step2_statistics.py                ← TF-IDF + enjeux
│   ├── step3_cross_segment.py             ← Chi²
│   ├── step4_tonality.py                  ← Tonalité (local, non utilisé)
│   ├── step5_verbatim_selection.py        ← MMR
│   ├── run_pipeline.py                    ← Orchestrateur principal
│   ├── run_with_mcp_data.py               ← Runner standalone steps 2+5
│   ├── extract_verbatims_prevention.py    ← Extracteur spécifique Prévention
│   ├── extract_verbatims_acces_soins.py   ← Extracteur spécifique Accès soins
│   ├── run_batch_prevention.py            ← Batch API tonalité Prévention
│   ├── run_batch_acces_soins.py           ← Batch API tonalité Accès soins
│   ├── extract_chi2_prevention.py         ← Extraction données Chi² Prévention
│   └── complete_prevention_pipeline.py    ← Chi² + enjeux depuis référentiel
│
├── referentiel_mutualite.json             ← Référentiel sémantique (groupes hiérarchiques)
├── themes_enriched_mapping.json           ← Mapping thèmes → questions → context_ids
│
├── output/
│   ├── acces_soins/                       ← Tonalité accès soins
│   ├── acces_soins_full/                  ← Pipeline complet accès soins
│   ├── prevention/                        ← Verbatims + tonalité prévention
│   └── prevention_full/                   ← Pipeline complet prévention
│
├── Fiche_thematique_Acces_aux_soins_v3.md  ← Version finale accès soins
├── Fiche_thematique_Acces_aux_soins_v3.docx
├── Fiche_thematique_Prevention_v1.md       ← Version finale prévention (contenu v2)
├── Fiche_thematique_Prevention_v2.docx
│
├── generate_docx_v3.py                    ← Générateur DOCX accès soins
├── generate_docx_prevention_v2.py         ← Générateur DOCX prévention
├── generate_docx_methodologie.py          ← Générateur DOCX note méthodologique
│
└── .venv/                                 ← Python 3.14 virtualenv
    └── (anthropic, sentence-transformers, scipy, scikit-learn, python-docx, pyyaml)
```

## Données de référence

### Base PostgreSQL (pg-mt)

- **Table principale** : `analyse_formatteddata` (id, value_text, context_id)
- **Groupes sémantiques** : `analyse_semanticgroup` (id, name, semantic_analysis_id)
- **Association** : `analyse_semanticgroup_validated_formatted_data` (semanticgroup_id, formatteddata_id)
- **Segments** : context_id 344-397 = citoyens, 398-440 = professionnels

### Référentiel sémantique

- Fichier : `referentiel_mutualite.json`
- Structure : array d'analyses, chacune avec `groupes_semantiques` hiérarchiques
- Clés : `titre` (pas `name`), `verbatims_valides_recursif` (pas `validated_count`), `children` (array récursif)

### Clé API Anthropic

La variable `ANTHROPIC_API_KEY` est configurée dans `~/.zshrc` (disponible dans tous les terminaux). Les scripts batch l'utilisent automatiquement via `os.environ.get("ANTHROPIC_API_KEY")`.

## Pièges connus et erreurs corrigées

1. **KeyError 'name' dans le référentiel** : utiliser `sg.get("titre", sg.get("name", "?"))` — le référentiel utilise `titre`, pas `name`
2. **KeyError 'groups' dans 01_extraction.json** : le fichier minimal doit contenir `"groups": []` pour que le step 2 fonctionne
3. **Limite 100K batch Anthropic** : découper en chunks de 100 000 max par batch
4. **Timeout MCP** : extraire par chunks de 10 000 verbatims max par requête SQL
5. **Labels de tonalité** : toujours normaliser (map "temoignage_vecu" → "témoignage vécu", "constat" → "factuel", etc.)
6. **Confiance tonalité** : le score de confiance retourné par Haiku oscille autour de 0.50 (modèle peu calibré) — ne pas filtrer dessus

## Prochaine session : workflow recommandé

Pour traiter la prochaine thématique (ex. `5_sante_travail`) :

1. **Identifier les context_ids et analysis_ids** dans le tableau ci-dessus
2. **Créer le script d'extraction** adapté (copier `extract_verbatims_prevention.py`, modifier les IDs)
3. **Extraire les verbatims** via MCP (chunks de 10K)
4. **Lancer steps 2+5** (TF-IDF + MMR) — le plus rapide, ~5 min
5. **Soumettre le batch tonalité** (Claude API) — 1 à 6h de traitement
6. **Extraire les données Chi²** et calculer (si thématique avec 2 segments)
7. **Compléter les enjeux** depuis le référentiel
8. **Pendant l'attente du batch** : rédiger la fiche (blocs 1, 3-5, 7-9 déjà disponibles)
9. **Dès le batch terminé** : intégrer la tonalité (blocs 2, 6)
10. **Générer le DOCX**

**Suggestion d'ordre de traitement** (par volume décroissant pour prioriser les thématiques majeures) :
- `9_financement` — Financement et épargne (88 092 vb validés, 1er rang)
- `5_sante_travail` — Santé au travail (70 639 vb, 4e rang)
- `7_efficience` — Efficience (62 770 vb, 5e rang)
- `10_sante_mentale` — Santé mentale
- `8_gouvernance` — Gouvernance
- `11_environnement` — Environnement
- `6_innovation` — Innovation
- `12_conditions_travail_pros` — Conditions de travail pros (pas de Chi²)
- `2_risques_prevoyance` — Risques, prévoyance (pas de Chi²)
- `4_handicap` — Handicap (pas de Chi²)
