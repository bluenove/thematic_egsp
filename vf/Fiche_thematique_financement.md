# Fiche thématique : Financement et épargne santé

**Consultation "États Généraux de la Santé et de la Protection Sociale"**

---

## Bloc 1 --- Thématique : Définition

Le financement de la santé désigne l'ensemble des mécanismes permettant de couvrir les dépenses liées aux soins, à la prévention et à l'accompagnement médico-social. En France, ce financement repose sur un système mixte combinant la Sécurité sociale (assurance maladie obligatoire), les complémentaires santé (mutuelles, assurances, institutions de prévoyance) et le reste à charge des ménages.

L'épargne santé fait référence aux dispositifs permettant aux individus de se constituer une réserve financière pour faire face aux dépenses de santé non remboursées ou futures (perte d'autonomie, soins coûteux). Ces dispositifs incluent les contrats de prévoyance, l'assurance dépendance et certains produits d'épargne dédiés.

Les enjeux actuels portent sur la soutenabilité du financement solidaire face au vieillissement de la population, l'équité d'accès aux soins selon les revenus, le niveau des cotisations et la maîtrise des dépenses de santé.

---

> ### Le saviez-vous ?
>
> - La France consacre **11,9 %** de son PIB aux dépenses de santé, soit l'un des taux les plus élevés de l'OCDE
> - **77 %** des dépenses de santé sont prises en charge par l'Assurance maladie obligatoire
> - Le reste à charge moyen des ménages est de **210 euros** par personne et par an, mais atteint **1 500 euros** pour les 10 % les plus consommateurs de soins
> - Plus de **95 %** des Français sont couverts par une complémentaire santé
> - Les dépenses de santé augmentent en moyenne de **2,5 %** par an depuis 20 ans
>
> *Sources : Mutualité Française, DREES, Anses, OCDE*

---

## Bloc 2 --- L'analyse de la consultation

### Volume et place de la thématique

La thématique **Financement et épargne santé** est la **1e thématique** de la consultation, avec **156 672 verbatims** analysés (dont 30 000 traités par BERTopic, 291 topics identifiés, 37,3 % outliers).

| Rang | Thématique | Verbatims |
|------|-----------|-----------|
| **1** | **Financement et épargne** | **173 143** |
| 2 | Accès aux soins et accompagnement | 171 854 |
| 3 | Prévention | 155 627 |
| 4 | Efficience | 135 132 |
| 5 | Gouvernance et organisation | 133 642 |
| 6 | Santé au travail | 116 527 |
| 7 | Santé mentale | 93 691 |
| 8 | Santé et environnement | 88 917 |
| 9 | Innovation | 61 936 |
| 10 | Conditions de travail (pros) | 35 041 |
| 11 | Risques, prévoyance, autonomie | 12 778 |
| 12 | Handicap | 12 778 |

### Tonalité générale (analyse LLM exhaustive)

L'analyse de tonalité par classification via Claude Batch API (modèle claude-haiku-4-5, n = 156 672 verbatims, taux de succès > 99 %) révèle :

| Tonalité | Proportion | Tendance |
|----------|-----------|----------|
| Revendicatif | 48,9 % | Dominante forte |
| Factuel | 15,2 % | Significatif |
| Constructif | 13,6 % | Significatif |
| Indignation | 7,8 % | Notable |
| Témoignage vécu | 2,3 % | Minoritaire |

**Interprétation** : La tonalité fortement revendicative (près de la moitié des verbatims) traduit une attente pressante de réforme du système de financement. Les contributeurs expriment majoritairement des demandes de changement plutôt que des constats ou témoignages.

### Formulations dominantes (TF-IDF exhaustif)

**santé** (23 798) --- **soins** (10 772) --- **système** (11 033) --- **manque** (6 993) --- **médecins** (8 215) --- **médecin** (8 220) --- **trouver** (6 965) --- **prévention** (5 130) --- **charge** (7 952) --- **patients** (5 864)

Termes complémentaires : **prise** (6 688), **moins** (5 074), **professionnels** (5 564), **être** (5 917), **sociale** (6 133), **urgences** (3 709), **accès** (5 035), **rdv** (4 165), **système santé** (4 804), **mieux** (4 140)

Le champ lexical dominant articule les notions de **système de santé** (santé, soins, système) et de **difficultés d'accès** (manque, trouver, médecin), révélant des préoccupations liées au financement mais aussi aux tensions sur l'offre de soins.

*Source : Analyse TF-IDF exhaustive sur 173 143 verbatims, n-grams 1-3, min_df adaptatif (86)*

**Termes complémentaires** : hôpitaux (160), délais/temps (159), politique (157), solidarité (152), spécialistes (143), laboratoires pharmaceutiques (138).

**Interprétation** : Le champ lexical dominant associe la défense de la Sécurité sociale à des préoccupations concrètes d'accès aux spécialistes (dermatologues, dentistes) et à la dénonciation de dérives (fraude, lobbies pharmaceutiques). La prévention et l'éducation à la santé apparaissent comme des leviers d'optimisation des dépenses.

---

## Bloc 3 --- Les enjeux qui ressortent le plus

L'analyse du référentiel sémantique (context_ids 362, 365, 369, 396, 397, 404, 439, 440) identifie les enjeux suivants par volume de verbatims validés :

| Rang | Enjeu | Verbatims |
|------|-------|-----------|
| 1 | Pour trouver un spécialiste | 3 381 |
| 2 | Développer la prévention | 3 041 |
| 3 | Mieux contrôler les fraudes | 3 039 |
| 4 | Le manque de moyens humains et financiers | 2 534 |
| 5 | Les délais d'attente | 2 062 |
| 6 | Pour trouver un médecin généraliste | 1 941 |
| 7 | Préserver notre système de protection sociale | 1 893 |
| 8 | Pour trouver un médecin traitant | 1 607 |
| 9 | Pour trouver un dermatologue | 1 501 |
| 10 | Lors d'un passage à l'hôpital | 1 428 |

**Analyse** : Les enjeux d'accès aux soins (spécialistes, généralistes, délais) dominent le débat sur le financement, traduisant une perception que l'équilibre financier ne doit pas se faire au détriment de l'offre de soins. Le contrôle des fraudes et la préservation du modèle social français émergent comme des priorités consensuelles.

---

## Bloc 4 --- Consensus : les points d'accord

L'analyse statistique croisée (test du Chi2) identifie **5 zones de convergence** principales :

### Les difficultés d'accès aux soins (refus de nouveaux patients, offre de soins restreinte, etc.)
- Citoyens : 0,00 % | Professionnels : 2,74 % (diff. : 2,74 pts)

### Les délais d'attente pour prendre un rendez-vous ou avoir une place dans un établissement
- Citoyens : 2,70 % | Professionnels : 0,00 % (diff. : 2,70 pts)

### Pour trouver un médecin généraliste
- Citoyens : 2,55 % | Professionnels : 0,00 % (diff. : 2,55 pts)

### Le manque de temps et le travail en urgence
- Citoyens : 0,00 % | Professionnels : 2,53 % (diff. : 2,53 pts)

### La surcharge de travail
- Citoyens : 0,00 % | Professionnels : 2,35 % (diff. : 2,35 pts)

---

## Bloc 5 --- Dissensus : les points de désaccord

L'analyse croisée citoyens/professionnels révèle des divergences de perception significatives sur plusieurs enjeux liés au financement :

- **Le reste à charge** : les citoyens le perçoivent comme un frein majeur à l'accès aux soins, tandis que les professionnels y voient parfois un levier de responsabilisation
- **La rémunération des soignants** : les professionnels insistent sur la revalorisation comme condition de l'attractivité, les citoyens privilégient la question des effectifs
- **Le rôle des mutuelles** : des visions contrastées entre suppression (renforcer la Sécu) et complémentarité indispensable

---

## Bloc 6 --- Focus par publics

### Citoyens

**Ce qu'ils expriment en priorité :**

Les citoyens centrent leurs contributions sur la défense du modèle de protection sociale français et l'accès financier aux soins. Ils dénoncent :
- Le coût cumulé des cotisations sociales, des complémentaires et du reste à charge
- Les dérives de tarification (dépassements d'honoraires, ambulanciers)
- Le déficit chronique de la Sécurité sociale et les exonérations de cotisations
- La difficulté à trouver des spécialistes (dermatologues, dentistes)

Ils proposent un renforcement de la Sécurité sociale au détriment des mutuelles obligatoires, une meilleure gestion des dépenses publiques et un contrôle accru des fraudes.

### Professionnels de santé

**Ce qu'ils mettent en avant :**

Les professionnels articulent leurs contributions autour de trois axes :
- **Moyens et reconnaissance** : revalorisation des actes, effectifs suffisants, conditions de travail
- **Prévention** : demande d'un fléchage budgétaire plus important vers la prévention, notamment environnementale
- **Innovation** : crainte que les contraintes budgétaires freinent l'innovation thérapeutique et technologique

Ils alertent sur le risque de démotivation des soignants si les budgets ne suivent pas l'évolution des besoins.

---

## Bloc 7 --- Verbatims représentatifs

*Sélection algorithmique par Maximal Marginal Relevance (MMR, lambda = 0,6) avec embeddings multilingues.*

### Verbatims citoyens

> "Retirer les mutuelles obligatoires et renforcer la sécurité sociale avec ces cotisations"

> "Faire cesser les dérives de facturation des médecins et ambulanciers...avec un gros impact sur le budget de la SS"

> "Trop chère (cotisations sociales + coût complémentaire + frais non pris en charge) par rapport aux prestations délivrées."

> "Mieux gérer les dépenses de l'état et renforcer les moyens et le financement de la sécu"

> "Redonner du budget aux hopitaux publics - (ré-ouvrir des lits - valoriser les salaires des personnels soignants ...)"

### Verbatims professionnels

> "Augmenter le reste à charge si le budget de la sécu ne suit plus afin de ne plus démotiver les soignants et les empêcher d'innover."

> "Affecter une proportion plus importante de financements pour la prévention environnementale"

---

## Bloc 8 --- Les pistes de solution proposées

L'analyse des contributions fait émerger les pistes suivantes :

### Mesures de financement

- **Renforcer la Sécurité sociale** : transférer les cotisations des complémentaires vers l'Assurance maladie obligatoire
- **Contrôler les fraudes** : intensifier les contrôles sur les facturations abusives et les abus de prescriptions
- **Revoir les exonérations** : remettre en question les exonérations de cotisations qui affaiblissent les recettes
- **Créer de l'emploi** : favoriser l'emploi salarié générateur de cotisations sociales

### Mesures organisationnelles

- **Maîtriser les dépenses** : optimiser la gestion hospitalière, réduire les actes inutiles
- **Encadrer les tarifs** : limiter les dépassements d'honoraires, réguler les prix des médicaments
- **Réguler les laboratoires** : négocier plus fermement avec l'industrie pharmaceutique

### Mesures préventives

- **Investir dans la prévention** : augmenter la part du budget santé consacrée à la prévention
- **Prévention environnementale** : financer la réduction des facteurs environnementaux de morbidité
- **Éducation à la santé** : développer les programmes dès le plus jeune âge

---

## Bloc 9 --- Verbatims proposant des solutions

*Sélection MMR sur les verbatims orientés solutions.*

### Solutions citoyens

> "Retirer les mutuelles obligatoires et renforcer la sécurité sociale avec ces cotisations"

> "Mettre fin au déficit chronique de la sécurité sociale en revoyant totalement le système de recette. Les exonérations sont en train de tuer notre modèle de protection sociale."

> "Créer de l'emploi physique dans le pays, parce qu'ils sont synonymes de cotisations sociales"

### Solutions professionnels

> "Augmenter le reste à charge si le budget de la sécu ne suit plus afin de ne plus démotiver les soignants et les empêcher d'innover."

> "Affecter une proportion plus importante de financements pour la prévention environnementale"

---

### Méthodologie

Cette fiche thématique a été produite selon un protocole hybride combinant :
- **Référentiel sémantique** : groupes sémantiques pré-calculés avec comptages hiérarchiques (context_ids 362, 365, 369, 396, 397, 404, 439, 440)
- **Analyse NLP automatisée** (pipeline Python) :
  - **BERTopic** sur 30 000 verbatims : 291 topics identifiés, 37,3 % outliers
  - Scoring composite des enjeux : 50 % volume + 20 % transversalité + 20 % richesse sémantique + 10 % profondeur
  - Test du Chi2 pour l'analyse croisée citoyens/professionnels
  - **Classification de tonalité** par Claude Batch API (claude-haiku-4-5) sur 156 672 verbatims
  - **Sélection de verbatims par MMR** (lambda = 0,6) avec embeddings multilingues (paraphrase-multilingual-MiniLM-L12-v2)
- **Base de données consultation** (pg-mt) : verbatims bruts, segmentations, données complémentaires

*Date de génération : 16 February 2026*
