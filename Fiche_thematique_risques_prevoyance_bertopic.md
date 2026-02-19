# Fiche thématique : Risques, prévoyance et autonomie

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 10,429 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Gestion des risques santé, prévoyance, perte d'autonomie et accompagnement.

**Note** : Cette thématique ne comprend que des réponses de professionnels.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - **1 travailleur sur 3** n'est pas du tout protégé en matière de prévoyance
> - Le **coût de l'imprévoyance** est estimé à **15 milliards d'euros par an** selon l'Observatoire du Groupe Vyv
> - La prévoyance permet de compléter les prestations de la Sécurité sociale en cas de **maladie, incapacité de travail, invalidité, dépendance ou décès**
> - Le niveau de protection des assurés sociaux est très **inégal** selon le champ professionnel
> - La **généralisation de la prévoyance** à tous les actifs permettrait de réduire le coût de cette protection et de mieux protéger tout le monde
> - En cas d'arrêt prolongé, il est essentiel de prévoir un accompagnement : **aide à domicile, soutien psychologique, assistance administrative**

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
- Topics identifiés : **134**
- Topic 0 (principal) : **4.08%** des verbatims
- Outliers : 24.6%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 426 | 4.08% | protection sociale, sociale, sécurité sociale, protection |
| 1 | - | 258 | 2.47% | protection, vulnérables, protège, protéger |
| 2 | - | 244 | 2.34% | bonne prise, prise charge, prise, charge |
| 3 | - | 228 | 2.19% | médecins, médecin, manque, professionnels santé |
| 4 | - | 191 | 1.83% | soigner, monde soigner, permet soigner, soigner monde |
| 5 | - | 179 | 1.72% | solidarité solidarité, solidarité, basé solidarité, basé |
| 6 | - | 171 | 1.64% | égalitaire, équitable, répartition, égalité |
| 7 | - | 149 | 1.43% | solidarité, solidarité permet, basé solidarité, solidaire |
| 8 | - | 139 | 1.33% | inégalités, redistribution, inégalités sociales, réduire |
| 9 | - | 134 | 1.28% | remboursement, remboursements, frais, charge financière |
| 10 | - | 110 | 1.05% | charge soins, financière, assurance, revenus |
| 11 | - | 109 | 1.05% | français, france, française, système santé |
| 12 | - | 106 | 1.02% | accessible, accès soin, nombre, grand nombre |
| 13 | - | 97 | 0.93% | maladie, maladies, face maladie, pathologies |
| 14 | - | 96 | 0.92% | âgées, personnes âgées, personnes, âge |
| 15 | - | 96 | 0.92% | gratuité, gratuité soins, gratuitement, gratuite |
| 16 | - | 95 | 0.91% | égalité soins, soins égalité, egalité, égalité |
| 17 | - | 86 | 0.82% | soins permet, permet accès, soins parce, accès soins |
| 18 | - | 86 | 0.82% | cher, dépenses, coûteux, coûte |
| 21 | - | 85 | 0.82% | pays, rapport pays, rapport, comparaison pays |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **protection sociale, sociale, sécurité sociale, protection, sécurité** (426 verbatims, 4.08%)
2. **protection, vulnérables, protège, protéger, protecteur** (258 verbatims, 2.47%)
3. **bonne prise, prise charge, prise, charge, bonne** (244 verbatims, 2.34%)
4. **médecins, médecin, manque, professionnels santé, patients** (228 verbatims, 2.19%)
5. **soigner, monde soigner, permet soigner, soigner monde, chacun soigner** (191 verbatims, 1.83%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 10,429 verbatims |
| BERTopic | HDBSCAN aggressive | 134 topics |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `risques_prevoyance`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*