# Fiche thématique : Efficience du système de santé

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 127,361 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Optimisation des ressources, efficacité des soins, organisation du système de santé.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - La consommation de soins et biens médicaux (CSBM) a augmenté de **+74% en valeur** de 2000 à 2020 et de **+26%** de 2015 à 2023
> - Le reste à charge des ménages est passé de **18% (2012) à 13%** de la CSBM
> - Les dérives de **surconsommation médicale**, de **sur-prescription** et de **fraudes** renchérissent les dépenses sans gain de qualité
> - En France, la fraude sociale représente environ **13 milliards d'euros par an**
> - L'**accès de plein droit** à la protection sociale de catégories fragiles et la gestion du RSA par Pôle emploi permettent de lutter contre le non-recours
> - 4 grands groupes détiennent **71% du marché de la biologie médicale** ; la moitié des EHPAD privés à but lucratif appartiennent à 5 grands groupes

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 127,361
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 59.7% |
| Constructif | 17.8% |
| Factuel | 9.5% |
| Indignation | 5.5% |
| Témoignage vécu | 0.3% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **291**
- Topic 0 (principal) : **2.85%** des verbatims
- Outliers : 38.0%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 856 | 2.85% | médicaments, pharmaceutiques, unité, gaspillage |
| 1 | - | 446 | 1.49% | système santé, système, santé système, santé |
| 2 | - | 418 | 1.39% | prévention, prévention prévention, développer prévention, prevention |
| 3 | - | 258 | 0.86% | attente, délais, temps, mois |
| 4 | - | 249 | 0.83% | système actuel, actuel, système, systeme |
| 5 | - | 240 | 0.8% | solidarité, solidaire, système solidaire, paix |
| 6 | - | 238 | 0.79% | business, santé santé, santé, droit |
| 7 | - | 212 | 0.71% | patient, responsabiliser patients, responsabiliser, patients |
| 8 | - | 203 | 0.68% | médecines, douces, homéopathie, ostéopathie |
| 9 | - | 190 | 0.63% | âgées, personnes âgées, vieillissement, seniors |
| 10 | - | 188 | 0.63% | français, france, française, système français |
| 11 | - | 180 | 0.6% | étrangers, immigration, migrants, étranger |
| 12 | - | 177 | 0.59% | riches, taxer, taxe, impôts |
| 13 | - | 175 | 0.58% | hôpitaux, hôpital public, hôpital, hôpitaux publics |
| 14 | - | 154 | 0.51% | tabac, alcool, drogue, drogues |
| 15 | - | 151 | 0.5% | accès soins, soins accès, accès, rapide |
| 16 | - | 150 | 0.5% | professionnels santé, former professionnels, santé former, professionnels |
| 17 | - | 147 | 0.49% | sécurité sociale, sécurité, sociale, système sécurité |
| 19 | - | 146 | 0.49% | protection sociale, protection, système protection, sociale |
| 18 | - | 146 | 0.49% | alimentation, saine, alimentation saine, manger |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **médicaments, pharmaceutiques, unité, gaspillage, laboratoires** (856 verbatims, 2.85%)
2. **système santé, système, santé système, santé, perdure** (446 verbatims, 1.49%)
3. **prévention, prévention prévention, développer prévention, prevention, développer** (418 verbatims, 1.39%)
4. **attente, délais, temps, mois, manque temps** (258 verbatims, 0.86%)
5. **système actuel, actuel, système, systeme, perdure** (249 verbatims, 0.83%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 127,361 verbatims |
| BERTopic | HDBSCAN aggressive | 291 topics |
| Tonalité | Claude Haiku (batch) | 135,132 analysés |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `efficience`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*