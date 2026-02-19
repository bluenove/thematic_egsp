# Pipeline NLP — États Généraux de la Santé et de la Protection Sociale

Analyse NLP d'une consultation publique nationale organisée par la **Mutualité Française**, couvrant **12 thématiques** de santé et protection sociale. Le corpus total dépasse **700 000 verbatims** issus de citoyens et de professionnels de santé.

Le pipeline produit pour chaque thématique une **fiche thématique** structurée (Markdown + DOCX), combinant analyse quantitative (TF-IDF, Chi², scoring d'enjeux) et qualitative (tonalité, verbatims représentatifs).

## Thématiques couvertes

| # | Thématique | Verbatims | Segments |
|---|-----------|-----------|----------|
| 1 | Accès aux soins | 82 488 | Citoyens + Pros |
| 2 | Prévention | 147 392 | Citoyens + Pros |
| 3 | Santé au travail | 70 639 | Citoyens + Pros |
| 4 | Financement et épargne | 88 092 | Citoyens + Pros |
| 5 | Efficience | 62 770 | Citoyens + Pros |
| 6 | Santé mentale | — | Citoyens + Pros |
| 7 | Gouvernance, organisation | — | Citoyens + Pros |
| 8 | Santé et environnement | — | Citoyens + Pros |
| 9 | Innovation | — | Citoyens + Pros |
| 10 | Conditions de travail (pros) | — | Pros uniquement |
| 11 | Risques, prévoyance, autonomie | — | Pros uniquement |
| 12 | Handicap | — | Pros uniquement |

## Pipeline en 5 étapes

```
Step 1  Extraction         → 01_extraction.json         Verbatims depuis PostgreSQL
Step 2  Statistiques       → 02_statistics.json         TF-IDF (n-grams 1-3) + scoring d'enjeux
Step 3  Analyse croisée    → 03_cross_segment.json      Chi² citoyens vs professionnels
Step 4  Tonalité           → 04_tonality.json           Classification via Claude Batch API
Step 5  Sélection          → 05_verbatim_selection.json MMR (Maximal Marginal Relevance)
```

### Modèles utilisés

| Composant | Modèle | Usage |
|-----------|--------|-------|
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` (384 dim.) | Sélection de verbatims par MMR |
| Tonalité | `claude-haiku-4-5-20251001` (Batch API) | Classification en 8 tons |
| TF-IDF | scikit-learn | Extraction de formulations dominantes |

### Structure des fiches thématiques (9 blocs)

1. **Définition** — Contexte et cadrage
2. **Analyse** — Volume, rang, tonalité, TF-IDF top 10
3. **Enjeux** — Top 5 enjeux scorés (composite : volume, transversalité, richesse, profondeur)
4. **Consensus** — Convergences citoyens/pros (Chi² diff < 3%)
5. **Dissensus** — Divergences citoyens/pros (Chi² diff ≥ 3%)
6. **Focus publics** — Analyse par segment avec tonalité par contexte
7. **Verbatims représentatifs** — 5 citoyens + 5 pros (MMR)
8. **Pistes de solution** — Structurées par levier d'action
9. **Verbatims solutions** — 3 citoyens + 5 pros (MMR)

## Structure du repo

```
├── pipeline/                    # Code du pipeline NLP
│   ├── pipeline_config.yaml     # Configuration centralisée
│   ├── config.py                # Chargeur config + référentiel
│   ├── step1_extraction.py      # Extraction depuis PostgreSQL
│   ├── step2_statistics.py      # TF-IDF + scoring d'enjeux
│   ├── step3_cross_segment.py   # Chi² croisé
│   ├── step4_tonality.py        # Tonalité (local)
│   ├── step5_verbatim_selection.py  # Sélection MMR
│   ├── run_pipeline.py          # Orchestrateur principal
│   ├── batch_tonality.py        # Soumission Claude Batch API
│   └── ...                      # Scripts d'extraction et utilitaires
│
├── vf/                          # Fiches thématiques finales (MD + DOCX)
├── output/                      # Données intermédiaires par thème
│   ├── {theme}/                 # Verbatims bruts + tonalité
│   └── {theme}_full/            # Résultats pipeline complets
│
├── referentiel_mutualite.json   # Référentiel sémantique hiérarchique
├── themes_enriched_mapping.json # Mapping thèmes → questions → context_ids
├── generate_*.py                # Générateurs DOCX
├── Note_methodologique_pipeline_NLP.md   # Note méthodologique complète
└── CLAUDE.md                    # Instructions projet pour Claude Code
```

## Prérequis

- Python 3.11+
- Accès à la base PostgreSQL (MCP server `pg-mt`)
- Clé API Anthropic (pour l'étape de tonalité)

### Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install scikit-learn scipy sentence-transformers pyyaml python-docx anthropic tqdm pandas numpy
```

## Usage

### Pipeline complet (une thématique)

```bash
# Adapter les context_ids dans pipeline_config.yaml puis :
python pipeline/run_pipeline.py --theme 1_prevention --output output/prevention_full
```

### Étapes individuelles

```bash
# TF-IDF + sélection de verbatims (steps 2 + 5)
python pipeline/run_with_mcp_data.py --theme 1_prevention

# Tonalité via Claude Batch API
python pipeline/batch_tonality.py --theme 1_prevention

# Génération DOCX
python generate_docx_prevention_v2.py
```

## Données

Les verbatims proviennent de la plateforme de consultation (base PostgreSQL). Les segments sont identifiés par `context_id` :
- **Citoyens** : context_ids 344–397
- **Professionnels** : context_ids 398–440

Le référentiel sémantique (`referentiel_mutualite.json`) contient la structure hiérarchique des groupes sémantiques pré-validés sur la plateforme, avec comptages récursifs par analyse.

## Méthodologie

La note méthodologique complète est disponible dans [`Note_methodologique_pipeline_NLP.md`](Note_methodologique_pipeline_NLP.md).

## Licence

Projet interne — Mutualité Française / bluenove.
