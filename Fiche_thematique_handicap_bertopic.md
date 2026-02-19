# Fiche thématique : Handicap

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 10,429 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Prise en charge du handicap, accessibilité, inclusion et accompagnement.

**Note** : Cette thématique ne comprend que des réponses de professionnels.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - **9,3 millions de personnes** en France déclarent apporter une aide régulière à un proche en situation de handicap ou de perte d'autonomie *(DREES 2021)*
> - Près d'**1 personne sur 4** de 55 à 65 ans se déclare proche aidant
> - **16% des étudiants** sont des aidants
> - D'ici 2030, les aidants représenteront **25% des actifs**
> - L'**habitat inclusif** (8 à 10 personnes) permet de répondre aux besoins de sécurisation et de vie collective, et participe à la prévention de la perte d'autonomie
> - La prévention a été définie par l'OMS comme « l'ensemble des mesures visant à réduire la gravité des maladies, des accidents et des handicaps »

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 10,429
- **Échantillon BERTopic** : 10,429

### Tonalité globale

| Tonalité | % |
|----------|---|
| Factuel | 43.0% |
| Revendicatif | 32.6% |
| Constructif | 16.0% |
| Indignation | 5.0% |
| Témoignage vécu | 2.1% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **137**
- Topic 0 (principal) : **4.06%** des verbatims
- Outliers : 29.5%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 423 | 4.06% | protection sociale, sociale, sécurité sociale, protection |
| 1 | - | 283 | 2.71% | médecins, manque, patients, médecin |
| 2 | - | 212 | 2.03% | bout, bout souffle, souffle, efficace |
| 3 | - | 197 | 1.89% | santé santé, santé, bonne santé, accès santé |
| 4 | - | 163 | 1.56% | égalitaire, équitable, répartition, chances |
| 5 | - | 142 | 1.36% | solidarité, solidarité solidarité, solidaire, modèle solidarité |
| 6 | - | 108 | 1.04% | remboursement, remboursements, frais, charge financière |
| 7 | - | 108 | 1.04% | domicile, ehpad, maintien, augmenter |
| 8 | - | 102 | 0.98% | nationale, solidarité nationale, république, démocratie |
| 10 | - | 101 | 0.97% | âgées, personnes âgées, personnes, âge |
| 9 | - | 101 | 0.97% | maladie, maladies, face maladie, pathologies |
| 11 | - | 99 | 0.95% | france, français, française, valeurs |
| 12 | - | 97 | 0.93% | égalité accès, égalité, accès soins, soins égalité |
| 13 | - | 95 | 0.91% | français, france, française, système santé |
| 14 | - | 95 | 0.91% | charge soins, revenus, financière, charge financière |
| 15 | - | 91 | 0.87% | gratuité, gratuité soins, gratuitement, gratuite |
| 16 | - | 89 | 0.85% | accessible, accès soin, soins accessibles, permet accès |
| 17 | - | 87 | 0.83% | soins permet, permet accès, accès soins, soins parce |
| 19 | - | 86 | 0.82% | pays, rapport pays, rapport, comparaison |
| 18 | - | 86 | 0.82% | cher, dépenses, coûteux, rendu |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **protection sociale, sociale, sécurité sociale, protection, sécurité** (423 verbatims, 4.06%)
2. **médecins, manque, patients, médecin, professionnels santé** (283 verbatims, 2.71%)
3. **bout, bout souffle, souffle, efficace, prises charge** (212 verbatims, 2.03%)
4. **santé santé, santé, bonne santé, accès santé, priorité** (197 verbatims, 1.89%)
5. **égalitaire, équitable, répartition, chances, égalité chances** (163 verbatims, 1.56%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 10,429 verbatims |
| BERTopic | HDBSCAN aggressive | 137 topics |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `handicap`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*