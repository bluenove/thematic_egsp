# Fiche thématique : Conditions de travail des professionnels

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 30,785 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Conditions d'exercice des professionnels de santé, charge de travail, rémunération, reconnaissance.

**Note** : Cette thématique ne comprend que des réponses de professionnels.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - Le secteur de la santé est classé en **2e position des secteurs les plus attractifs** auprès des jeunes de 16 à 20 ans *(Ipsos 2024)*
> - **Surcharge de travail**, pénurie de personnel et dévalorisation des métiers du soin sont les principales revendications
> - De nombreux **freins à rejoindre le social et médico-social** : conditions difficiles, horaires décalés, rémunération insuffisante, stress, manque de reconnaissance
> - Les médecins n'entendent plus aujourd'hui travailler **60 heures par semaine** comme autrefois
> - L'enjeu est d'**améliorer l'attractivité** par la revalorisation des tarifs, l'amélioration des conditions de travail et l'allégement des contraintes d'installation
> - Le déséquilibre vie personnelle / vie professionnelle est fréquemment cité

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 30,785
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 44.0% |
| Constructif | 1.7% |
| Factuel | 37.6% |
| Indignation | 9.9% |
| Témoignage vécu | 4.4% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **334**
- Topic 0 (principal) : **1.35%** des verbatims
- Outliers : 35.0%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 406 | 1.35% | inflation, suit inflation, suit, suivent inflation |
| 1 | - | 399 | 1.33% | exigence, patients, patients patients, exigence patients |
| 2 | - | 345 | 1.15% | salariale, salaires, salaire, privé |
| 3 | - | 303 | 1.01% | manque temps, temps, temps patient, temps patients |
| 4 | - | 268 | 0.89% | accès soins, soins, accès, difficulté accès |
| 5 | - | 232 | 0.77% | payer, patients, remboursés, remboursement |
| 7 | - | 214 | 0.71% | financement, financements, manque financement, ehpad |
| 6 | - | 214 | 0.71% | domicile, maintien domicile, maintien, logement |
| 8 | - | 193 | 0.64% | consultations, consultation, temps consultation, consultations longues |
| 9 | - | 170 | 0.57% | infirmière, infirmiers, infirmières, infirmier |
| 10 | - | 170 | 0.57% | spécialistes, accès spécialistes, spécialistes manque, spécialiste |
| 11 | - | 165 | 0.55% | demandes, répondre, répondre demande, demande |
| 12 | - | 163 | 0.54% | france, français, europe, pays |
| 13 | - | 156 | 0.52% | libéraux, libéral, libérale, exercice libéral |
| 14 | - | 150 | 0.5% | coût vie, coût, vie, augmentation coût |
| 15 | - | 147 | 0.49% | trouver médecin, trouver, médecin traitant, médecin |
| 16 | - | 141 | 0.47% | études, années études, diplôme, niveau études |
| 17 | - | 139 | 0.46% | hôpital, hôpitaux, hôpital public, hospitalisation |
| 18 | - | 138 | 0.46% | medecin, médecine, thérapies, rembourser |
| 19 | - | 135 | 0.45% | psychiatrie, psychiatre, psychiatres, cmp |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **inflation, suit inflation, suit, suivent inflation, amo** (406 verbatims, 1.35%)
2. **exigence, patients, patients patients, exigence patients, certains patients** (399 verbatims, 1.33%)
3. **salariale, salaires, salaire, privé, bas** (345 verbatims, 1.15%)
4. **manque temps, temps, temps patient, temps patients, patient** (303 verbatims, 1.01%)
5. **accès soins, soins, accès, difficulté accès, soins difficultés** (268 verbatims, 0.89%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 30,785 verbatims |
| BERTopic | HDBSCAN aggressive | 334 topics |
| Tonalité | Claude Haiku (batch) | 35,041 analysés |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `conditions_travail`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*