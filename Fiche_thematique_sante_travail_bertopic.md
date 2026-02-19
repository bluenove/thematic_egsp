# Fiche thématique : Santé au travail

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 94,825 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Conditions de travail, santé au travail, risques professionnels et prévention en milieu professionnel.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - Le changement climatique a des impacts directs sur la santé professionnelle : **15 des 17 risques professionnels** listés par l'Anses seront affectés et potentiellement accrus
> - Les travailleurs extérieurs seront particulièrement exposés aux vagues de chaleur avec des risques accrus de **trébuchement, de chutes de hauteur**
> - Les médecins du travail sont passés d'une logique de gestion des arrêts maladie à une logique de **bien-être, qualité de vie au travail (QVT)** et prévention des RPS
> - La **prévention au travail** représente un effet de levier vers une culture partagée de la prévention
> - **Surcharge de travail**, pénurie de personnel soignant et perception de dévalorisation des métiers du soin sont fréquemment cités comme freins

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 94,825
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 35.2% |
| Factuel | 32.1% |
| Constructif | 20.2% |
| Indignation | 8.2% |
| Pragmatique | 1.2% |
| Témoignage vécu | 0.9% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **348**
- Topic 0 (principal) : **2.65%** des verbatims
- Outliers : 31.1%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 796 | 2.65% | santé mentale, mentale, maladies mentales, mentales |
| 1 | - | 303 | 1.01% | activité physique, physique, activité, physique adaptée |
| 2 | - | 250 | 0.83% | médias, anxiogènes, infos, informations |
| 3 | - | 249 | 0.83% | écoute, écouter, écouté, lieux |
| 4 | - | 248 | 0.83% | médicaments, médicament, médecines douces, médecines |
| 5 | - | 247 | 0.82% | patients, patient, exigence, certains patients |
| 6 | - | 205 | 0.68% | conditions travail, travail, conditions, charge travail |
| 7 | - | 199 | 0.66% | prévention prévention, prévention, prevention, actions prévention |
| 8 | - | 198 | 0.66% | temps, besoin temps, prendre temps, temps soi |
| 9 | - | 189 | 0.63% | stress, gestion stress, gérer stress, réduire stress |
| 10 | - | 187 | 0.62% | école, éducation, enseignants, scolaire |
| 11 | - | 183 | 0.61% | psychologues, psychologue, accès psychologues, rembourser |
| 12 | - | 183 | 0.61% | manque médecins, médecin, médecins, médecin traitant |
| 13 | - | 182 | 0.61% | réseaux sociaux, réseaux, sociaux, limiter réseaux |
| 14 | - | 175 | 0.58% | accueil, structures accueil, lieux, centres |
| 15 | - | 172 | 0.57% | lien social, social, lien, liens |
| 16 | - | 171 | 0.57% | sommeil, dormir, mieux dormir, qualité |
| 17 | - | 165 | 0.55% | promotion santé, santé, promotion, bilan santé |
| 18 | - | 163 | 0.54% | administratives, contraintes administratives, administrative, lourdeur |
| 19 | - | 161 | 0.54% | hygiène, hygiène vie, bonne hygiène, vie |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **santé mentale, mentale, maladies mentales, mentales, santé** (796 verbatims, 2.65%)
2. **activité physique, physique, activité, physique adaptée, activités physiques** (303 verbatims, 1.01%)
3. **médias, anxiogènes, infos, informations, nouvelles** (250 verbatims, 0.83%)
4. **écoute, écouter, écouté, lieux, bienveillance** (249 verbatims, 0.83%)
5. **médicaments, médicament, médecines douces, médecines, prescription** (248 verbatims, 0.83%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 94,825 verbatims |
| BERTopic | HDBSCAN aggressive | 348 topics |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `sante_travail`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*