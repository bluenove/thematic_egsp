# Fiche thématique : Innovation en santé

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 60,163 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Nouvelles technologies, innovation médicale, transformation numérique du système de santé.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - Des **innovations technologiques** sont développées au service de la prise en charge de la santé mentale : **réalité virtuelle**, nouvelles formes d'accompagnement numérique
> - Le numérique facilite la **coordination des parcours de soins** et le partage d'informations entre professionnels
> - La **télémédecine** et les **maisons de santé pluriprofessionnelles** permettent de répondre aux déserts médicaux
> - La prévention devient de plus en plus **personnalisée** grâce aux technologies : caractéristiques biologiques, modes de vie, préférences individuelles
> - L'**intelligence artificielle** et les données de santé ouvrent des perspectives pour le dépistage précoce et le suivi des patients
> - Les outils numériques doivent rester au service de **l'humain** et de la relation soignant-soigné

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 60,163
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 51.1% |
| Constructif | 34.9% |
| Factuel | 3.3% |
| Indignation | 6.5% |
| Témoignage vécu | 1.1% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **296**
- Topic 0 (principal) : **3.09%** des verbatims
- Outliers : 37.2%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 927 | 3.09% | français, france, française, étrangers |
| 1 | - | 574 | 1.91% | sécurité sociale, sécurité, sociale, mutuelles |
| 2 | - | 513 | 1.71% | prévention, prévention prévention, prevention, développer prévention |
| 3 | - | 272 | 0.91% | médecines, douces, médecines douces, alternatives |
| 4 | - | 271 | 0.9% | riches, taxer, taxes, impôts |
| 5 | - | 252 | 0.84% | âgées, personnes âgées, vieillissement, âge |
| 6 | - | 225 | 0.75% | pharmaceutiques, laboratoires, laboratoires pharmaceutiques, pharmaceutique |
| 7 | - | 222 | 0.74% | patient, patients, responsabiliser patients, malades |
| 8 | - | 220 | 0.73% | mentale, santé mentale, psychologues, psychiatrie |
| 9 | - | 215 | 0.72% | soignants, soignant, soignants mieux, personnels soignants |
| 10 | - | 204 | 0.68% | chasse, préventif, essentiel, superflu |
| 11 | - | 187 | 0.62% | éducation santé, éducation, école, jeune âge |
| 12 | - | 183 | 0.61% | financement, financière, financements, financiers |
| 13 | - | 173 | 0.58% | libéraux, libérale, libéral, libérales |
| 14 | - | 158 | 0.53% | métiers, métiers soin, professionnels, formation |
| 16 | - | 144 | 0.48% | sport, sportives, sportive, activités |
| 15 | - | 144 | 0.48% | retraite, retraités, retraites, capitalisation |
| 17 | - | 138 | 0.46% | tabac, alcool, addictions, drogue |
| 18 | - | 137 | 0.46% | système santé, système, promotion santé, espace santé |
| 19 | - | 134 | 0.45% | budget, budget santé, financiarisation, financiarisation santé |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **français, france, française, étrangers, viennent** (927 verbatims, 3.09%)
2. **sécurité sociale, sécurité, sociale, mutuelles, sociale sécurité** (574 verbatims, 1.91%)
3. **prévention, prévention prévention, prevention, développer prévention, prévention développer** (513 verbatims, 1.71%)
4. **médecines, douces, médecines douces, alternatives, ostéopathie** (272 verbatims, 0.91%)
5. **riches, taxer, taxes, impôts, taxe** (271 verbatims, 0.9%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 60,163 verbatims |
| BERTopic | HDBSCAN aggressive | 296 topics |
| Tonalité | Claude Haiku (batch) | 61,936 analysés |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `innovation`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*