# Fiche thématique : Santé et environnement

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 73,755 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Liens entre environnement et santé, pollution, qualité de vie et prévention environnementale.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - **80% de nos déterminants de santé** sont influencés par des éléments extérieurs au système de santé : environnement, alimentation, habitat, éducation
> - **1 décès sur 4 dans le monde** est lié à l'environnement
> - En France, **48 000 à 97 000 décès prématurés par an** sont liés à la pollution atmosphérique *(France Stratégie 2022)*
> - Les phénomènes météorologiques extrêmes ont **augmenté de 40% depuis 1980** *(GIEC 2024)*
> - En Europe, **plus de 175 000 personnes** meurent des effets de la chaleur chaque année *(OMS 2024)*
> - Un réchauffement de +2,5°C pourrait exposer **plus d'1 milliard de personnes** à des conditions incompatibles avec le travail pendant au moins 1 mois/an
> - **1 million d'espèces** sont menacées d'extinction d'ici 2050
>
> *« La santé des êtres humains et celle de notre planète sont inextricablement liées. »* — Directeur général de l'OMS, 2023

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 73,755
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 33.9% |
| Constructif | 27.0% |
| Factuel | 9.6% |
| Indignation | 4.7% |
| Témoignage vécu | 4.0% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **313**
- Topic 0 (principal) : **1.21%** des verbatims
- Outliers : 33.1%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 363 | 1.21% | politiques, dirigeants, gouvernement, politique |
| 1 | - | 308 | 1.03% | système actuel, actuel, système, système perdure |
| 2 | - | 297 | 0.99% | solidarité, solidaire, système solidaire, fraternité |
| 3 | - | 252 | 0.84% | alimentation saine, saine, bio, sains |
| 4 | - | 235 | 0.78% | prévention, prévention prévention, actions prévention, prevention |
| 6 | - | 232 | 0.77% | personnes âgées, âgées, seniors, âge |
| 5 | - | 232 | 0.77% | france, français, francais, pays |
| 7 | - | 230 | 0.77% | suis, sais, me, ai |
| 8 | - | 228 | 0.76% | sport, sportive, incitation sport, activité sportive |
| 9 | - | 225 | 0.75% | voiture, transports, vélo, mobilité |
| 10 | - | 211 | 0.7% | santé mentale, mentale, veiller santé, charge santé |
| 11 | - | 203 | 0.68% | conseils, conseil, accompagnement conseils, conseils accompagnement |
| 13 | - | 196 | 0.65% | activité physique, physique, activité, activités physiques |
| 12 | - | 196 | 0.65% | santé santé, profits, santé devienne, business |
| 14 | - | 191 | 0.64% | professionnels santé, professionnels, santé professionnels, professionnel santé |
| 15 | - | 188 | 0.63% | professionnel, professionnels, accompagnement professionnel, accompagnement professionnels |
| 16 | - | 188 | 0.63% | français, france, française, système santé |
| 17 | - | 179 | 0.6% | système santé, système, santé perdure, maintenir système |
| 18 | - | 179 | 0.6% | protection sociale, protection, système protection, sociale |
| 19 | - | 167 | 0.56% | éducation santé, éducation, école, santé éducation |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **politiques, dirigeants, gouvernement, politique, citoyens** (363 verbatims, 1.21%)
2. **système actuel, actuel, système, système perdure, perdure** (308 verbatims, 1.03%)
3. **solidarité, solidaire, système solidaire, fraternité, système solidarité** (297 verbatims, 0.99%)
4. **alimentation saine, saine, bio, sains, manger** (252 verbatims, 0.84%)
5. **prévention, prévention prévention, actions prévention, prevention, développer prévention** (235 verbatims, 0.78%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 73,755 verbatims |
| BERTopic | HDBSCAN aggressive | 313 topics |
| Tonalité | Claude Haiku (batch) | 88,917 analysés |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `environnement`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*