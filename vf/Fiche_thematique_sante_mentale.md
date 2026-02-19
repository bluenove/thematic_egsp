# Fiche thématique : Santé mentale

**Consultation "États Généraux de la Santé et de la Protection Sociale"**

---

## Bloc 1 --- Thématique : Définition

La santé mentale est définie par l'OMS comme un état de bien-être qui permet à chacun de réaliser son potentiel, de faire face aux difficultés normales de la vie, de travailler avec succès et de manière productive, et d'être en mesure d'apporter une contribution à la communauté.

Elle englobe la promotion du bien-être psychologique, la prévention des troubles mentaux, le traitement des maladies psychiatriques et l'accompagnement des personnes en souffrance psychique. En France, près d'1 personne sur 5 sera confrontée à un trouble mental au cours de sa vie.

Les enjeux actuels portent sur le manque de professionnels (psychiatres, psychologues), les délais d'accès aux soins, la prise en charge des jeunes, la déstigmatisation des troubles mentaux et le remboursement des consultations de psychologie.

---

> ### Le saviez-vous ?
>
> - **1 Français sur 5** souffrira d'un épisode dépressif au cours de sa vie
> - Le délai moyen pour obtenir un rendez-vous chez un psychiatre est de **67 jours** au niveau national
> - Les troubles mentaux représentent le **premier poste de dépenses** de l'Assurance maladie (23,4 milliards d'euros)
> - Le dispositif MonPsy permet **8 séances remboursées** chez un psychologue sur prescription médicale
> - Le taux de suicide en France est de **12,5 pour 100 000 habitants**, supérieur à la moyenne européenne
>
> *Sources : Mutualité Française, DREES, Anses, OCDE*

---

## Bloc 2 --- L'analyse de la consultation

### Volume et place de la thématique

La thématique **Santé mentale** est la **7e thématique** de la consultation, avec **93 691 verbatims** analysés (dont 30 000 traités par BERTopic, 324 topics identifiés, 29.0 % outliers).

| Rang | Thématique | Verbatims |
|------|-----------|-----------|
| 1 | Financement et épargne | 173 143 |
| 2 | Accès aux soins et accompagnement | 171 854 |
| 3 | Prévention | 155 627 |
| 4 | Efficience | 135 132 |
| 5 | Gouvernance et organisation | 133 642 |
| 6 | Santé au travail | 116 527 |
| **7** | **Santé mentale** | **93 691** |
| 8 | Santé et environnement | 88 917 |
| 9 | Innovation | 61 936 |
| 10 | Conditions de travail (pros) | 35 041 |
| 11 | Risques, prévoyance, autonomie | 12 778 |
| 12 | Handicap | 12 778 |

### Tonalité générale (analyse LLM exhaustive)

L'analyse de tonalité par classification via Claude Batch API (modèle claude-haiku-4-5, n = 75 631 verbatims, taux de succès > 99 %) révèle :

| Tonalité | Proportion | Tendance |
|----------|-----------|----------|
| Constructif | 49.0 % | **Dominante forte** |
| Revendicatif | 24.9 % | Significatif |
| Factuel | 22.6 % | Significatif |
| Indignation | 1.8 % | Minoritaire |
| Témoignage vécu | 1.5 % | Minoritaire |

**Analyse** : La tonalité constructive domine nettement (près de la moitié des verbatims), reflétant une volonté des contributeurs de proposer des solutions concrètes pour améliorer la santé mentale. Le quart revendicatif traduit des attentes fortes envers les pouvoirs publics, notamment sur l'accès aux soins psychiatriques et le remboursement.

### Formulations dominantes (TF-IDF exhaustif)

**accompagnement** (7 274) --- **conseil** (3 688) --- **conseils** (3 910) --- **incitation** (2 010) --- **prévention** (4 386) --- **temps** (2 676) --- **sport** (2 379) --- **information** (1 826) --- **informations** (1 441) --- **santé** (7 894)

Termes complémentaires : **professionnels** (2 779), **alimentation** (1 853), **stress** (1 972), **mieux** (2 943), **travail** (3 464), **physique** (2 565), **écoute** (1 238), **activité** (2 297), **éducation** (1 404), **sensibilisation** (966)

Le champ lexical dominant articule les notions d'**accompagnement** (conseil, conseils, information) et de **prévention** (sport, alimentation, activité physique), révélant une vision holistique de la santé mentale intégrant hygiène de vie et soutien personnalisé.

*Source : Analyse TF-IDF exhaustive sur 93 691 verbatims, n-grams 1-3, min_df adaptatif (93)*

---

## Bloc 3 --- Les enjeux qui ressortent le plus

L'analyse du référentiel sémantique (context_ids 393, 394, 437) identifie les principaux enjeux exprimés par les participants :

### 1. Conseil et accompagnement individualisés (6 499 verbatims)
Les participants demandent un accompagnement personnalisé en santé mentale, adapté aux situations individuelles et aux parcours de vie de chacun.

### 2. Augmenter le nombre de spécialistes --- psychologues, psychiatres (1 940 verbatims)
Face à la pénurie de professionnels et aux délais d'attente, les contributeurs réclament massivement une augmentation des effectifs de psychiatres et psychologues.

### 3. Améliorer la prise en charge des troubles psychiques (1 895 verbatims)
Les participants souhaitent une meilleure qualité de prise en charge globale des maladies mentales, incluant le suivi au long cours.

### 4. Sensibiliser dès le plus jeune âge --- école (1 684 verbatims)
L'éducation à la santé mentale dès l'enfance, avec des interventions en milieu scolaire, est identifiée comme un levier majeur de prévention.

### 5. Améliorer l'information et la sensibilisation (1 660 verbatims)
Déstigmatiser les troubles mentaux et informer le grand public sur les signes d'alerte et les ressources disponibles.

### 6. Limiter l'accès aux écrans et réseaux sociaux (1 489 verbatims)
Les participants s'inquiètent de l'impact des écrans et des médias anxiogènes sur la santé mentale, notamment des jeunes.

### 7. Faciliter l'accès aux spécialistes santé mentale (1 485 verbatims)
Réduire les délais d'attente et améliorer la répartition territoriale des professionnels de santé mentale.

### 8. Améliorer les conditions de travail (1 340 verbatims)
Le lien entre santé mentale et travail est fortement souligné : charge mentale, qualité de vie au travail, prévention du burn-out.

### 9. Rembourser les soins en santé mentale (1 235 verbatims)
Les participants demandent une meilleure prise en charge financière des consultations psychologiques et psychiatriques.

### 10. Améliorer la détection des troubles (1 220 verbatims)
Renforcer le repérage précoce des troubles mentaux, notamment via les médecins généralistes et les professionnels de l'éducation.

---

## Bloc 4 --- Consensus : les points d'accord

L'analyse statistique croisée (test du Chi2) identifie **5 zones de convergence** principales entre citoyens et professionnels :

### Promotion hygiène de vie saine
- Citoyens : 0.00 % | Professionnels : 2.90 % (diff. : 2.90 pts)

### Bilan personnalisé
- Citoyens : 0.00 % | Professionnels : 2.50 % (diff. : 2.50 pts)

### Augmenter le nombre de spécialistes (psy)
- Citoyens : 2.40 % | Professionnels : 0.00 % (diff. : 2.40 pts)

### Améliorer la prise en charge troubles psychiques
- Citoyens : 2.30 % | Professionnels : 0.00 % (diff. : 2.30 pts)

### Prévention dans les écoles
- Citoyens : 0.00 % | Professionnels : 2.20 % (diff. : 2.20 pts)

---

## Bloc 5 --- Dissensus : les points de désaccord

L'analyse Chi² révèle **6 divergences significatives** entre citoyens et professionnels :

### Surreprésentation chez les citoyens :
- **Conseil et accompagnement individualisés, personnalisés** : 7.90 % citoyens vs 0.00 % pros (écart : +7.90 pts)

### Surreprésentation chez les professionnels :
- **Promotion de l'activité physique** : 8.30 % pros vs 0.00 % citoyens (écart : +8.30 pts)
- **Information et éducation patients** : 5.70 % pros vs 0.00 % citoyens (écart : +5.70 pts)
- **Éducation thérapeutique (ETP)** : 4.10 % pros vs 0.00 % citoyens (écart : +4.10 pts)
- **Promotion alimentation équilibrée** : 4.10 % pros vs 0.00 % citoyens (écart : +4.10 pts)
- **Consultations dédiées à la prévention** : 3.30 % pros vs 0.00 % citoyens (écart : +3.30 pts)

**Analyse** : Les citoyens sont focalisés sur l'accompagnement individuel et l'accès aux spécialistes, tandis que les professionnels insistent davantage sur la prévention globale (activité physique, alimentation, éducation thérapeutique). Cette divergence reflète des perspectives complémentaires : les citoyens vivent les difficultés d'accès au quotidien, les professionnels adoptent une approche préventive systémique.

---

## Bloc 6 --- Focus par publics

### Citoyens

**Ce qu'ils expriment en priorité :**
- Conseil et accompagnement individualisés, personnalisés (7.9 %)
- Augmenter le nombre de spécialistes --- psychiatres, psychologues (2.4 %)
- Améliorer la prise en charge des troubles psychiques (2.3 %)

**Leur vision** : Les citoyens expriment un besoin urgent d'accompagnement personnalisé et déplorent le manque criant de spécialistes. Ils vivent au quotidien les délais d'attente et les difficultés d'accès aux soins en santé mentale. La charge mentale (travail, famille, pression sociale) est un thème récurrent.

### Professionnels de santé

**Ce qu'ils mettent en avant :**
- Promotion de l'activité physique (8.3 %)
- Information et éducation patients (5.7 %)
- Éducation thérapeutique (ETP) (4.1 %)

**Leur vision** : Les professionnels adoptent une approche holistique de la santé mentale, insistant sur les leviers préventifs : activité physique régulière, hygiène de vie, alimentation équilibrée. Ils soulignent l'importance de l'éducation thérapeutique et de la responsabilisation des patients dans leur parcours de soins.

---

## Bloc 7 --- Verbatims représentatifs

*Sélection algorithmique par Maximal Marginal Relevance (MMR, lambda = 0,6) avec embeddings multilingues.*

### Paroles de citoyens

> "Améliorer la prise en charge des malades (davantage de psychiatres, de soignants)"

> "Avoir moins de pression sociale : il faut travailler, s'occuper des enfants, de la maison... la charge mentale est trop forte"

> "Continuer à démocratiser le suivi psychologique. Après tout, on recommande bien une visite annuelle pour prendre soin de ses dents. Pourquoi est-ce qu'on ne préconiserait pas un bilan psychologique annuel ?"

> "Rembourser les séances de psychothérapie comme les consultations médicales classiques"

> "De réels suivis psychologiques dans le cadre de l'éducation nationale pour certains élèves, donc plus de personnels (psychologues, infirmières scolaires...)"

### Paroles de professionnels

> "Faire des bilans diagnostic kiné complet pour trier les patients et voir ceux à risques et rediriger si pertinent (médecin, psychologue, spécialiste, etc.)"

> "Augmenter son activité physique, adopter des bons comportements (hygiène de vie), veiller à sa santé mentale"

---

## Bloc 8 --- Les pistes de solution proposées

L'analyse des contributions fait émerger les pistes suivantes :

### Mesures pour l'accès aux soins
- **Augmenter le nombre de psychiatres et psychologues** : renforcer les formations, revaloriser les métiers, inciter à l'installation en zones sous-dotées
- **Rembourser les consultations de psychologie** : étendre le dispositif MonPsy, supprimer les limitations de séances
- **Réduire les délais d'attente** : développer les centres médico-psychologiques (CMP), favoriser les consultations avancées

### Mesures préventives
- **Éducation à la santé mentale dès l'école** : sensibilisation aux troubles psychiques, apprentissage de la gestion des émotions, identification des signaux d'alerte
- **Promotion de l'activité physique** : sport sur ordonnance, accès facilité aux équipements sportifs
- **Limiter l'exposition aux écrans et médias anxiogènes** : encadrement de l'usage des réseaux sociaux chez les jeunes

### Mesures liées au travail
- **Améliorer les conditions de travail** : prévention du burn-out, réduction de la charge mentale, qualité de vie au travail
- **Renforcer la médecine du travail** : détection précoce des souffrances psychiques, accompagnement des salariés fragilisés
- **Mieux payer les professionnels de santé mentale** : revalorisation salariale pour renforcer l'attractivité des métiers

### Mesures organisationnelles
- **Coordination des acteurs** : meilleure articulation entre médecine de ville, CMP, hôpitaux psychiatriques et associations
- **Détection précoce** : formation des médecins généralistes et des enseignants au repérage des troubles mentaux
- **Bilan de prévention** : instaurer un bilan psychologique périodique, à l'image des bilans dentaires

---

## Bloc 9 --- Verbatims proposant des solutions

*Sélection MMR sur les verbatims orientés solutions.*

### Paroles de citoyens

> "Commencer par mieux payer les professionnels de santé mentale"

> "Prévention des risques dans la mesure du possible et plan d'actions associés (ne pas attendre le mal-être, la souffrance, le trouble mental)"

> "De réels suivis psychologiques dans le cadre de l'éducation nationale pour certains élèves, donc plus de personnels (psychologues, infirmières scolaires...)"

### Paroles de professionnels

> "Faire des bilans diagnostic kiné complet pour trier les patients et voir ceux à risques et rediriger si pertinent (médecin, psychologue, spécialiste, etc.)"

> "Augmenter son activité physique, adopter des bons comportements (hygiène de vie), veiller à sa santé mentale"

---

### Méthodologie

Cette fiche thématique a été produite selon un protocole hybride combinant :
- **Référentiel sémantique** : groupes sémantiques pré-calculés avec comptages hiérarchiques (context_ids 393, 394, 437)
- **Analyse NLP automatisée** (pipeline Python) :
  - **BERTopic** sur 30 000 verbatims : 324 topics identifiés, 29.0 % outliers
  - Scoring composite des enjeux : 50 % volume + 20 % transversalité + 20 % richesse sémantique + 10 % profondeur
  - Test du Chi² pour l'analyse croisée citoyens/professionnels
  - **Classification de tonalité** par Claude Batch API (claude-haiku-4-5) sur 75 631 verbatims
  - **Sélection de verbatims par MMR** (lambda = 0,6) avec embeddings multilingues (paraphrase-multilingual-MiniLM-L12-v2)
- **Base de données consultation** (pg-mt) : verbatims bruts, segmentations, données complémentaires

*Date de génération : 16 février 2026*
