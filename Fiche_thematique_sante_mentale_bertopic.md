# Fiche thématique : Santé mentale

**États Généraux de la Santé et de la Protection Sociale**
*Analyse de 75,631 verbatims — Mutualité Française, 2024-2025*

---

## 1. Définition et cadrage

Bien-être psychologique, troubles mentaux, accès aux soins psychiatriques et psychologiques.

### Le saviez-vous ?

> **Source : Socle documentaire — Mutualité Française**
>
> - **62% des Français** déclarent avoir déjà souffert au cours de leur vie d'un trouble de santé mentale *(Odoxa 2025)*
> - **13 millions de Français** souffrent de troubles psychiques
> - À l'échelle mondiale, **1 jeune âgé de 10 à 19 ans sur 7** souffre d'un trouble mental *(OMS 2025)*
> - Le **suicide est la 3e cause de décès** chez les 15-29 ans *(OMS 2025)*
> - La santé mentale des jeunes est une **véritable urgence sociale**, ils sont exposés au risque d'isolement, au sentiment d'éco-anxiété et au stress de l'avenir
> - Les défis : **déstigmatisation**, **dépistage précoce** et diffusion de la bonne connaissance de la santé mentale

---

## 2. Analyse quantitative

### Volume

- **Verbatims analysés** : 75,631
- **Échantillon BERTopic** : 30,000

### Tonalité globale

| Tonalité | % |
|----------|---|
| Revendicatif | 24.9% |
| Constructif | 49.0% |
| Factuel | 22.6% |
| Indignation | 1.8% |
| Témoignage vécu | 1.5% |

---

## 3. Topics découverts (BERTopic)

**Méthode** : HDBSCAN agressif (min_cluster_size=20)
- Topics identifiés : **324**
- Topic 0 (principal) : **2.3%** des verbatims
- Outliers : 29.0%

### Top 20 topics

| # | Topic | Vb | % | Mots-clés |
|---|-------|------|-----|-----------|
| 0 | - | 689 | 2.3% | activité physique, physique, activité, physiques |
| 1 | - | 576 | 1.92% | professionnels, professionnel, personnel, former professionnels |
| 2 | - | 293 | 0.98% | professionnels santé, professionnels, former professionnels, professionnel santé |
| 3 | - | 274 | 0.91% | psychiatrie, psychiatriques, psychiatrique, hôpitaux psychiatriques |
| 4 | - | 268 | 0.89% | lien social, social, lien, liens sociaux |
| 5 | - | 264 | 0.88% | conseils, conseils conseils, conseils accompagnement, conseil |
| 6 | - | 229 | 0.76% | sport, sportive, incitation sport, pratique sportive |
| 7 | - | 226 | 0.75% | médias, anxiogènes, infos, négatives |
| 8 | - | 209 | 0.7% | âgées, personnes âgées, vieillissement, vieillir |
| 9 | - | 196 | 0.65% | école, écoles, éducation, scolaire |
| 10 | - | 190 | 0.63% | hygiène, hygiène vie, vie, bonne |
| 11 | - | 189 | 0.63% | temps travail, temps, réduire temps, semaine |
| 12 | - | 185 | 0.62% | travail, vie travail, qualité vie, monde travail |
| 13 | - | 175 | 0.58% | saine, bio, alimentation saine, sains |
| 14 | - | 169 | 0.56% | sommeil, dormir, mieux dormir, qualité |
| 15 | - | 168 | 0.56% | psychiatres, psychiatre, former psychiatres, médecins psychiatres |
| 16 | - | 159 | 0.53% | politiques, gouvernement, politique, dirigeants |
| 17 | - | 157 | 0.52% | voiture, transports, vélo, commun |
| 18 | - | 157 | 0.52% | accès soins, soins, accès, offre soins |
| 19 | - | 154 | 0.51% | sédentarité, jugement, précarité, lutter |

---

## 4. Synthèse des enjeux

### Enjeux majeurs identifiés par BERTopic

1. **activité physique, physique, activité, physiques, activités physiques** (689 verbatims, 2.3%)
2. **professionnels, professionnel, personnel, former professionnels, professionnels formés** (576 verbatims, 1.92%)
3. **professionnels santé, professionnels, former professionnels, professionnel santé, personnels santé** (293 verbatims, 0.98%)
4. **psychiatrie, psychiatriques, psychiatrique, hôpitaux psychiatriques, hôpitaux** (274 verbatims, 0.91%)
5. **lien social, social, lien, liens sociaux, liens** (268 verbatims, 0.89%)

---

## 5. Pistes de solution

*À compléter avec les verbatims proposant des solutions.*

---

## Méthodologie

### Pipeline NLP

| Étape | Méthode | Résultat |
|-------|---------|----------|
| Extraction | MCP PostgreSQL | 75,631 verbatims |
| BERTopic | HDBSCAN aggressive | 324 topics |
| Tonalité | Claude Haiku (batch) | 93,691 analysés |

### Sources

- Base de données : `pg-mt` (consultation États Généraux)
- Thème : `sante_mentale`

---

*Fiche générée le 15 February 2026 — Pipeline BERTopic aggressive*