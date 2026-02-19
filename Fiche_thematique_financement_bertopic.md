# Fiche thématique : Financement et épargne santé

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 156,672 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Financement du système de santé, cotisations, épargne santé et répartition des ressources.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - La santé représente en moyenne **15% du revenu des ménages**
> - Les dépenses de santé s'établissent à environ **12% du PIB** en 2023
> - Les cotisations sociales représentent **59% des ressources** des organismes de protection sociale en 2024 (contre 98% en 1980)
> - Le système de santé coûte **11€ par jour et par assuré social** (12€ en Allemagne, 22€ aux États-Unis)
> - La prévention représente environ **3,9% des dépenses de santé** en France (moyenne UE : 5,5%)
> - La fraude sociale est estimée à **13 milliards d'euros par an** ; 80% provient du non-paiement des cotisations sociales *(Haut Conseil du financement de la protection sociale, 2024)*
> - Le déficit de la protection sociale pourrait atteindre **28,4 milliards d'euros** selon les projections

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 156,672
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 48.9% |
| Constructif | 13.6% |
| Factuel | 15.2% |
| Indignation | 7.8% |
| Témoignage vécu | 2.3% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **291**
- Topic 0 (principal) : **2.68%** des verbatims
- Outliers : 37.3%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 803 | 2.68% | sociale, sécurité sociale, sécurité, protection sociale |
| 1 | - | 785 | 2.62% | france, français, française, étrangers |
| 2 | - | 472 | 1.57% | dermatologue, dermatologie, dermatologues, esthétique |
| 3 | - | 410 | 1.37% | dentiste, dentaires, dentaire, soins dentaires |
| 4 | - | 342 | 1.14% | prévention, prévention prévention, développer prévention, prevention |
| 5 | - | 263 | 0.88% | médecines, douces, médecines douces, medecin |
| 6 | - | 258 | 0.86% | éducation, éducation santé, école, jeune |
| 7 | - | 224 | 0.75% | business, santé santé, marchandise, santé |
| 8 | - | 218 | 0.73% | fraude, fraudes, lutter fraude, lutter |
| 9 | - | 166 | 0.55% | former médecins, former, médecins, médecins généralistes |
| 10 | - | 160 | 0.53% | hôpitaux, hôpital, hôpital public, hopitaux |
| 12 | - | 159 | 0.53% | temps, manque temps, attente, temps attente |
| 11 | - | 159 | 0.53% | délais, temps, attente, temps attente |
| 13 | - | 157 | 0.52% | politique, politiques, gouvernement, long terme |
| 14 | - | 152 | 0.51% | solidarité, solidaire, fraternité, solidarité nationale |
| 15 | - | 151 | 0.5% | sante, medecins, etrangers, medecin |
| 16 | - | 150 | 0.5% | ai, avais, suis, me |
| 17 | - | 143 | 0.48% | spécialistes, rdv spécialiste, rdv spécialistes, spécialiste |
| 18 | - | 141 | 0.47% | acteur santé, acteur, responsable, chacun |
| 20 | - | 138 | 0.46% | pharmaceutiques, laboratoires, laboratoires pharmaceutiques, pharmaceutique |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **sociale, sécurité sociale, sécurité, protection sociale, protection** (803 verbatims, 2.68%)
2. **france, français, française, étrangers, pays** (785 verbatims, 2.62%)
3. **dermatologue, dermatologie, dermatologues, esthétique, impossible** (472 verbatims, 1.57%)
4. **dentiste, dentaires, dentaire, soins dentaires, dents** (410 verbatims, 1.37%)
5. **prévention, prévention prévention, développer prévention, prevention, développer** (342 verbatims, 1.14%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 156,672 verbatims |
| BERTopic | HDBSCAN aggressive | 291 topics |
| Tonalité | Claude Haiku (batch) | 173,143 analysés |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `financement`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*