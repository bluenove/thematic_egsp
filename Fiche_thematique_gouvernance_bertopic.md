# Fiche thématique : Gouvernance et organisation

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 30,000 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Organisation du système de santé, gouvernance, coordination des acteurs et politiques de santé.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - **80% de la fraude sociale** provient du non-paiement des cotisations sociales ; 15% d'actes fictifs par certains professionnels de santé *(Haut Conseil du financement de la protection sociale)*
> - La lutte contre les fraudes et les abus est, pour **91% des Français**, une priorité pour l'avenir de la protection sociale
> - **55% des Français** se déclarent confiants quant à l'avenir du système de santé du pays (contre 62% des Suédois et 58% des Allemands)
> - Les **déserts médicaux** concernent près d'un tiers de la population française, rurale mais aussi périurbaine
> - 4 grands groupes (dont 3 étrangers) détiennent **71% du marché privé de la biologie médicale**
> - La moitié des EHPAD privés à but lucratif appartiennent à **5 grands groupes**

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 30,000
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 48.6% |
| Constructif | 34.6% |
| Factuel | 11.8% |
| Indignation | 4.4% |
| Témoignage vécu | 0.5% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **277**
- Topic 0 (principal) : **3.09%** des verbatims
- Outliers : 35.5%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 926 | 3.09% | france, français, française, pays |
| 1 | - | 867 | 2.89% | médicaments, pharmaceutiques, laboratoires, unité |
| 2 | - | 442 | 1.47% | prévention, développer prévention, prevention, augmenter prévention |
| 3 | - | 324 | 1.08% | médecines, douces, alternatives, médecine |
| 4 | - | 297 | 0.99% | patients, patient, certains patients, charge patients |
| 5 | - | 286 | 0.95% | système actuel, actuel, système, perdure |
| 6 | - | 274 | 0.91% | éducation, éducation santé, jeune âge, jeune |
| 7 | - | 239 | 0.8% | âgées, personnes âgées, vieillissement, vieillissement population |
| 8 | - | 226 | 0.75% | attente, mois, délais, rdv |
| 9 | - | 213 | 0.71% | solidarité, solidaire, système solidaire, collective |
| 10 | - | 175 | 0.58% | générations, futures, générations futures, avenir |
| 11 | - | 168 | 0.56% | sécurité sociale, sécurité, sociale, système sécurité |
| 12 | - | 164 | 0.55% | attente, liste attente, liste, délais |
| 13 | - | 157 | 0.52% | maladies, maladie, arrêts, arrêts maladie |
| 14 | - | 155 | 0.52% | hôpital, hôpital public, hôpitaux, public |
| 15 | - | 148 | 0.49% | médecin, médecin traitant, traitant, trouver médecin |
| 16 | - | 147 | 0.49% | accès soins, soins accès, accès, soins |
| 17 | - | 146 | 0.49% | protection sociale, protection, système protection, sociale |
| 18 | - | 142 | 0.47% | fraude, fraudes, fraudeurs, lutter fraude |
| 19 | - | 139 | 0.46% | déserts, déserts médicaux, médicaux, installation |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **france, français, française, pays, étrangers** (926 verbatims, 3.09%)
2. **médicaments, pharmaceutiques, laboratoires, unité, gaspillage** (867 verbatims, 2.89%)
3. **prévention, développer prévention, prevention, augmenter prévention, développer** (442 verbatims, 1.47%)
4. **médecines, douces, alternatives, médecine, médecines douces** (324 verbatims, 1.08%)
5. **patients, patient, certains patients, charge patients, responsabiliser patients** (297 verbatims, 0.99%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 30,000 verbatims |
| BERTopic | HDBSCAN aggressive | 277 topics |
| Tonalité | Claude Haiku (batch) | 133,642 analysés |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `gouvernance`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*