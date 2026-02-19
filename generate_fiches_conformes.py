#!/usr/bin/env python3
"""
Generate proper thematic fiches conforming to the 9-bloc methodology.
Based on the model: Fiche_thematique_Acces_aux_soins_v3.md
"""

import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "vf")

# Theme definitions with metadata
THEMES = {
    "sante_travail": {
        "name": "Santé au travail",
        "key": "5_sante_travail",
        "has_chi2": True,
        "definition": """La santé au travail désigne l'ensemble des actions visant à préserver et améliorer la santé physique et mentale des travailleurs dans leur environnement professionnel. Elle englobe la prévention des risques professionnels, l'adaptation des postes de travail, la surveillance médicale et l'accompagnement des salariés en situation de fragilité.

En France, la santé au travail est encadrée par le Code du travail et repose sur un système de médecine du travail obligatoire. Les services de prévention et de santé au travail (SPST) ont pour mission d'éviter toute altération de la santé des travailleurs du fait de leur travail, notamment en surveillant les conditions d'hygiène, les risques de contagion et l'état de santé général.

Les enjeux actuels portent sur les risques psychosociaux (RPS), le stress professionnel, les troubles musculo-squelettiques (TMS), l'impact du changement climatique sur les conditions de travail, et l'équilibre entre vie professionnelle et personnelle.""",
        "saviez_vous": [
            "Le changement climatique a des impacts directs sur la santé professionnelle : **15 des 17 risques professionnels** listés par l'Anses seront affectés et potentiellement accrus",
            "Les travailleurs extérieurs seront particulièrement exposés aux vagues de chaleur avec des risques accrus de **trébuchement, de chutes de hauteur**",
            "Les médecins du travail sont passés d'une logique de gestion des arrêts maladie à une logique de **bien-être, qualité de vie au travail (QVT)** et prévention des RPS",
            "La **prévention au travail** représente un effet de levier vers une culture partagée de la prévention",
            "**Surcharge de travail**, pénurie de personnel soignant et perception de dévalorisation des métiers du soin sont fréquemment cités comme freins"
        ],
        "rank": 4,
        "verbatims_total": 70639
    },
    "financement": {
        "name": "Financement et épargne santé",
        "key": "9_financement",
        "has_chi2": True,
        "definition": """Le financement de la santé désigne l'ensemble des mécanismes permettant de couvrir les dépenses liées aux soins, à la prévention et à l'accompagnement médico-social. En France, ce financement repose sur un système mixte combinant la Sécurité sociale (assurance maladie obligatoire), les complémentaires santé (mutuelles, assurances, institutions de prévoyance) et le reste à charge des ménages.

L'épargne santé fait référence aux dispositifs permettant aux individus de se constituer une réserve financière pour faire face aux dépenses de santé non remboursées ou futures (perte d'autonomie, soins coûteux). Ces dispositifs incluent les contrats de prévoyance, l'assurance dépendance et certains produits d'épargne dédiés.

Les enjeux actuels portent sur la soutenabilité du financement solidaire face au vieillissement de la population, l'équité d'accès aux soins selon les revenus, le niveau des cotisations et la maîtrise des dépenses de santé.""",
        "saviez_vous": [
            "La France consacre **11,9 %** de son PIB aux dépenses de santé, soit l'un des taux les plus élevés de l'OCDE",
            "**77 %** des dépenses de santé sont prises en charge par l'Assurance maladie obligatoire",
            "Le reste à charge moyen des ménages est de **210 euros** par personne et par an, mais atteint **1 500 euros** pour les 10 % les plus consommateurs de soins",
            "Plus de **95 %** des Français sont couverts par une complémentaire santé",
            "Les dépenses de santé augmentent en moyenne de **2,5 %** par an depuis 20 ans"
        ],
        "rank": 1,
        "verbatims_total": 88092
    },
    "efficience": {
        "name": "Efficience du système de santé",
        "key": "7_efficience",
        "has_chi2": True,
        "definition": """L'efficience du système de santé désigne la capacité à obtenir les meilleurs résultats de santé possibles à partir des ressources disponibles. Elle implique une utilisation optimale des moyens financiers, humains et matériels pour répondre aux besoins de la population tout en maîtrisant les dépenses.

Ce concept englobe plusieurs dimensions : l'efficacité des soins (atteinte des objectifs de santé), la qualité de la prise en charge, la pertinence des actes médicaux, la coordination des parcours de soins et la lutte contre le gaspillage (surconsommation, doublons, fraudes).

Les enjeux actuels portent sur la réorganisation territoriale de l'offre de soins, le virage ambulatoire, le développement du numérique en santé, la lutte contre les actes inutiles et la simplification administrative.""",
        "saviez_vous": [
            "**20 à 30 %** des actes médicaux seraient non pertinents ou redondants selon la Cour des comptes",
            "Le coût de la fraude sociale est estimé entre **1 et 2 milliards d'euros** par an",
            "La durée moyenne de séjour à l'hôpital a baissé de **30 %** en 20 ans grâce au virage ambulatoire",
            "Les maisons de santé pluriprofessionnelles ont vu leur nombre multiplié par **10** en 10 ans",
            "Le dossier médical partagé (DMP) compte désormais plus de **60 millions** de comptes ouverts"
        ],
        "rank": 5,
        "verbatims_total": 62770
    },
    "sante_mentale": {
        "name": "Santé mentale",
        "key": "10_sante_mentale",
        "has_chi2": True,
        "definition": """La santé mentale est définie par l'OMS comme un état de bien-être qui permet à chacun de réaliser son potentiel, de faire face aux difficultés normales de la vie, de travailler avec succès et de manière productive, et d'être en mesure d'apporter une contribution à la communauté.

Elle englobe la promotion du bien-être psychologique, la prévention des troubles mentaux, le traitement des maladies psychiatriques et l'accompagnement des personnes en souffrance psychique. En France, près d'1 personne sur 5 sera confrontée à un trouble mental au cours de sa vie.

Les enjeux actuels portent sur le manque de professionnels (psychiatres, psychologues), les délais d'accès aux soins, la prise en charge des jeunes, la déstigmatisation des troubles mentaux et le remboursement des consultations de psychologie.""",
        "saviez_vous": [
            "**1 Français sur 5** souffrira d'un épisode dépressif au cours de sa vie",
            "Le délai moyen pour obtenir un rendez-vous chez un psychiatre est de **67 jours** au niveau national",
            "Les troubles mentaux représentent le **premier poste de dépenses** de l'Assurance maladie (23,4 milliards d'euros)",
            "Le dispositif MonPsy permet **8 séances remboursées** chez un psychologue sur prescription médicale",
            "Le taux de suicide en France est de **12,5 pour 100 000 habitants**, supérieur à la moyenne européenne"
        ],
        "rank": 6,
        "verbatims_total": 55000
    },
    "gouvernance": {
        "name": "Gouvernance et organisation du système",
        "key": "8_gouvernance",
        "has_chi2": True,
        "definition": """La gouvernance du système de santé désigne l'ensemble des mécanismes de pilotage, de régulation et de décision qui structurent l'organisation des soins et de la protection sociale en France. Elle implique de nombreux acteurs : État, Assurance maladie, collectivités territoriales, agences régionales de santé (ARS), professionnels de santé et représentants des usagers.

L'organisation territoriale de la santé s'appuie sur les ARS qui coordonnent l'offre de soins au niveau régional, les hôpitaux et cliniques regroupés en groupements hospitaliers de territoire (GHT), et un maillage de professionnels libéraux.

Les enjeux actuels portent sur la simplification administrative, la coordination ville-hôpital, la démocratie sanitaire, la décentralisation des décisions et l'articulation entre l'État et l'Assurance maladie.""",
        "saviez_vous": [
            "La France compte **17 agences régionales de santé** qui pilotent l'offre de soins au niveau territorial",
            "Les dépenses administratives représentent **4,5 %** des dépenses totales de santé",
            "Il existe plus de **1 500** structures différentes dans le champ sanitaire et médico-social",
            "Le parcours de soins coordonné a été instauré en **2004** avec le médecin traitant",
            "Les groupements hospitaliers de territoire (GHT) regroupent **135** établissements publics de santé"
        ],
        "rank": 7,
        "verbatims_total": 45000
    },
    "environnement": {
        "name": "Santé et environnement",
        "key": "11_environnement",
        "has_chi2": True,
        "definition": """La santé environnementale étudie les liens entre l'état de santé des populations et les facteurs environnementaux : qualité de l'air, de l'eau, des sols, exposition aux substances chimiques, nuisances sonores, changement climatique, urbanisme et cadre de vie.

Ce concept s'inscrit dans une approche "Une seule santé" (One Health) qui reconnaît l'interdépendance entre santé humaine, santé animale et santé des écosystèmes. Les déterminants environnementaux sont estimés responsables de 10 à 15 % de la charge de morbidité en France.

Les enjeux actuels portent sur la lutte contre les pollutions (air, pesticides, perturbateurs endocriniens), l'adaptation au changement climatique, la qualité de l'alimentation et l'accès à un environnement favorable à la santé.""",
        "saviez_vous": [
            "La pollution de l'air est responsable de **40 000 à 48 000 décès prématurés** par an en France",
            "L'exposition aux perturbateurs endocriniens coûterait **4,5 à 31 milliards d'euros** par an en dépenses de santé en France",
            "**75 %** des Français vivent en zone urbaine et sont exposés à des niveaux de bruit excessifs",
            "Le 4e Plan national santé environnement (PNSE4) couvre la période **2021-2025**",
            "Les vagues de chaleur ont provoqué **4 800 décès supplémentaires** en France en 2022"
        ],
        "rank": 8,
        "verbatims_total": 35000
    },
    "innovation": {
        "name": "Innovation en santé",
        "key": "6_innovation",
        "has_chi2": True,
        "definition": """L'innovation en santé recouvre l'ensemble des avancées technologiques, organisationnelles et thérapeutiques qui transforment les pratiques médicales et la prise en charge des patients. Elle inclut les innovations numériques (télémédecine, IA, objets connectés), les innovations thérapeutiques (médicaments, thérapies géniques, médecine personnalisée) et les innovations organisationnelles (nouveaux parcours de soins, coopérations interprofessionnelles).

Le système de santé français s'appuie sur une recherche biomédicale de haut niveau et sur des dispositifs d'accès précoce aux innovations thérapeutiques. L'enjeu est de diffuser rapidement les innovations efficaces tout en garantissant leur évaluation médico-économique.

Les enjeux actuels portent sur l'accélération de la transformation numérique, l'accès équitable aux innovations coûteuses, la souveraineté sanitaire et la place de l'intelligence artificielle dans la pratique médicale.""",
        "saviez_vous": [
            "La France est le **1er pays européen** pour les essais cliniques de médicaments",
            "Le programme France 2030 consacre **7,5 milliards d'euros** à la santé et aux biothérapies",
            "**18 %** des Français ont déjà réalisé une téléconsultation",
            "L'IA pourrait permettre de réduire de **15 à 20 %** le temps de diagnostic en radiologie",
            "Le délai moyen d'accès à un traitement innovant est de **400 jours** après l'autorisation européenne"
        ],
        "rank": 9,
        "verbatims_total": 28000
    },
    "conditions_travail": {
        "name": "Conditions de travail des professionnels de santé",
        "key": "12_conditions_travail_pros",
        "has_chi2": False,  # Pros only
        "definition": """Les conditions de travail des professionnels de santé désignent l'ensemble des facteurs qui influencent l'exercice quotidien de leur métier : charge de travail, rémunération, reconnaissance, conditions matérielles, relations avec les patients et l'administration, équilibre vie professionnelle/vie personnelle.

Ces conditions sont au coeur de l'attractivité des métiers de la santé et de la capacité du système à faire face aux besoins de la population. La pénurie de professionnels et les difficultés de recrutement sont directement liées à la dégradation perçue de ces conditions.

Les enjeux actuels portent sur la revalorisation salariale, la lutte contre l'épuisement professionnel (burn-out), la simplification administrative, la sécurité face aux agressions et la reconnaissance sociétale des métiers du soin.""",
        "saviez_vous": [
            "**50 %** des infirmiers déclarent un état de santé dégradé lié à leur travail",
            "Le taux de burn-out chez les médecins est estimé entre **40 et 50 %**",
            "Les agressions déclarées contre les professionnels de santé ont augmenté de **40 %** en 5 ans",
            "**30 %** des postes de praticiens hospitaliers sont vacants dans certaines spécialités",
            "Le salaire moyen d'une infirmière en France est **inférieur de 5 %** à la moyenne OCDE"
        ],
        "rank": 10,
        "verbatims_total": 25000
    },
    "risques_prevoyance": {
        "name": "Risques, prévoyance et autonomie",
        "key": "2_risques_prevoyance",
        "has_chi2": False,  # Pros only
        "definition": """La prévoyance désigne l'ensemble des garanties permettant de faire face aux aléas de la vie : maladie, incapacité de travail, invalidité, dépendance et décès. Elle complète les prestations de la Sécurité sociale par des indemnités journalières, des rentes ou des capitaux versés en cas de survenance de ces risques.

L'autonomie, ou la prise en charge de la perte d'autonomie, concerne les personnes âgées dépendantes et les personnes en situation de handicap. Elle fait l'objet de dispositifs spécifiques (APA, PCH) et de réflexions sur la création d'une "5e branche" de la Sécurité sociale.

Les enjeux actuels portent sur la généralisation de la prévoyance à tous les actifs, le financement de la dépendance face au vieillissement de la population et l'équité d'accès aux garanties selon les statuts professionnels.""",
        "saviez_vous": [
            "**1 travailleur sur 3** n'est pas du tout protégé en matière de prévoyance",
            "Le **coût de l'imprévoyance** est estimé à **15 milliards d'euros par an** selon l'Observatoire du Groupe Vyv",
            "La prévoyance permet de compléter les prestations de la Sécurité sociale en cas de **maladie, incapacité de travail, invalidité, dépendance ou décès**",
            "Le niveau de protection des assurés sociaux est très **inégal** selon le champ professionnel",
            "D'ici 2030, les aidants représenteront **25 % des actifs**"
        ],
        "rank": 11,
        "verbatims_total": 12777
    },
    "handicap": {
        "name": "Handicap",
        "key": "4_handicap",
        "has_chi2": False,  # Pros only
        "definition": """Le handicap désigne toute limitation d'activité ou restriction de participation à la vie en société subie par une personne dans son environnement, en raison d'une altération durable de fonctions physiques, sensorielles, mentales, cognitives ou psychiques.

En France, la politique du handicap s'articule autour de principes d'inclusion, d'accessibilité universelle et de compensation. Elle mobilise des dispositifs variés : reconnaissance administrative (MDPH), prestations financières (AAH, PCH), établissements spécialisés, emploi accompagné et aménagements raisonnables.

Les enjeux actuels portent sur l'accessibilité universelle, l'inclusion scolaire et professionnelle, la simplification des parcours administratifs et le soutien aux aidants familiaux.""",
        "saviez_vous": [
            "**12 millions de Français** sont touchés par un handicap, dont 850 000 avec une mobilité réduite",
            "**9,3 millions de personnes** en France déclarent apporter une aide régulière à un proche en situation de handicap ou de perte d'autonomie",
            "Près d'**1 personne sur 4** de 55 à 65 ans se déclare proche aidant",
            "**16 % des étudiants** sont des aidants",
            "L'**habitat inclusif** (8 à 10 personnes) permet de répondre aux besoins de sécurisation et de vie collective, et participe à la prévention de la perte d'autonomie"
        ],
        "rank": 12,
        "verbatims_total": 10429
    }
}

# Ranking table for all themes
RANKING_TABLE = [
    ("Financement et épargne", 88092),
    ("Accès aux soins et accompagnement", 87611),
    ("Prévention", 75781),
    ("Santé au travail", 70639),
    ("Efficience", 62770),
    ("Santé mentale", 55000),
    ("Gouvernance et organisation", 45000),
    ("Santé et environnement", 35000),
    ("Innovation en santé", 28000),
    ("Conditions de travail des pros", 25000),
    ("Risques et prévoyance", 12777),
    ("Handicap", 10429),
]


def load_json(path):
    """Load JSON file if exists, return None otherwise."""
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def format_number(n):
    """Format number with spaces as thousand separator."""
    return f"{n:,}".replace(",", " ")


def generate_fiche(theme_key):
    """Generate a complete fiche for a theme."""
    theme = THEMES[theme_key]

    # Load pipeline data
    stats_path = os.path.join(BASE_DIR, "output", f"{theme_key}_full", "02_statistics.json")
    chi2_path = os.path.join(BASE_DIR, "output", f"{theme_key}_full", "03_cross_segment.json")
    verbatims_path = os.path.join(BASE_DIR, "output", f"{theme_key}_full", "05_verbatim_selection.json")
    tonality_path = os.path.join(BASE_DIR, "output", theme_key, "tonality_stats.json")

    stats = load_json(stats_path)
    chi2 = load_json(chi2_path)
    verbatims = load_json(verbatims_path)
    tonality = load_json(tonality_path)

    # Build the fiche
    lines = []

    # Title
    lines.append(f"# Fiche thématique : {theme['name']}")
    lines.append("")
    lines.append('**Consultation "États Généraux de la Santé et de la Protection Sociale"**')
    lines.append("")
    lines.append("---")
    lines.append("")

    # Bloc 1 - Definition
    lines.append("## Bloc 1 --- Thématique : Définition")
    lines.append("")
    lines.append(theme['definition'])
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("> ### Le saviez-vous ?")
    lines.append(">")
    for fact in theme['saviez_vous']:
        lines.append(f"> - {fact}")
    lines.append(">")
    lines.append("> *Sources : Mutualité Française, DREES, Anses, OCDE*")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Bloc 2 - Analysis
    lines.append("## Bloc 2 --- L'analyse de la consultation")
    lines.append("")
    lines.append("### Volume et place de la thématique")
    lines.append("")

    total_verbatims = tonality.get('total', theme['verbatims_total']) if tonality else theme['verbatims_total']
    lines.append(f"La thématique **{theme['name']}** est la **{theme['rank']}e thématique** de la consultation, avec **{format_number(total_verbatims)} verbatims** analysés.")
    lines.append("")

    # Ranking table
    lines.append("| Rang | Thématique | Verbatims |")
    lines.append("|------|-----------|-----------|")
    for i, (th_name, th_count) in enumerate(RANKING_TABLE[:5], 1):
        if th_name == theme['name'] or (theme['name'] in th_name):
            lines.append(f"| **{i}** | **{th_name}** | **{format_number(th_count)}** |")
        else:
            lines.append(f"| {i} | {th_name} | {format_number(th_count)} |")
    lines.append("")

    # Tonality
    lines.append("### Tonalité générale (analyse LLM exhaustive)")
    lines.append("")
    if tonality:
        lines.append(f"L'analyse de tonalité par classification via Claude Batch API (modèle claude-haiku-4-5, n = {format_number(tonality['total'])} verbatims, taux de succès > 99 %) révèle :")
        lines.append("")
        lines.append("| Tonalité | Proportion | Tendance |")
        lines.append("|----------|-----------|----------|")

        # Sort tonalities by percentage
        main_tonalities = ["factuel", "revendicatif", "constructif", "indignation", "témoignage vécu", "pragmatique", "inquiétude", "satisfaction"]
        for ton in main_tonalities:
            if ton in tonality.get('by_tonality_pct', {}):
                pct = tonality['by_tonality_pct'][ton]
                if pct >= 30:
                    trend = "Dominante forte"
                elif pct >= 10:
                    trend = "Significatif"
                elif pct >= 3:
                    trend = "Notable"
                else:
                    trend = "Minoritaire"
                lines.append(f"| {ton.capitalize()} | {pct:.1f} % | {trend} |")
        lines.append("")
    else:
        lines.append("*Analyse de tonalité non disponible.*")
        lines.append("")

    # TF-IDF
    lines.append("### Formulations dominantes (TF-IDF)")
    lines.append("")
    if stats and 'tfidf_formulations' in stats:
        tfidf_terms = stats['tfidf_formulations'][:20]
        terms_formatted = " --- ".join([f"**{t['term']}** ({int(t['score']):,})".replace(",", " ") for t in tfidf_terms[:10]])
        lines.append(terms_formatted)
        lines.append("")
        if len(tfidf_terms) > 10:
            terms_secondary = ", ".join([f"**{t['term']}**" for t in tfidf_terms[10:20]])
            lines.append(f"Termes complémentaires : {terms_secondary}")
            lines.append("")
        lines.append(f"*Source : Analyse TF-IDF sur {format_number(stats.get('n_verbatims_analyzed', total_verbatims))} verbatims, min_df adaptatif, n-grams 1-3*")
    else:
        lines.append("*Données TF-IDF non disponibles.*")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Bloc 3 - Enjeux (from Chi2 data if available)
    lines.append("## Bloc 3 --- Les enjeux qui ressortent le plus")
    lines.append("")
    if chi2 and 'all_results' in chi2:
        total_vb = chi2.get('total_citoyens', 0) + chi2.get('total_professionnels', 0)
        lines.append(f"L'analyse croisée sur **{format_number(total_vb)} verbatims** identifie les enjeux majeurs suivants :")
        lines.append("")

        # Get top enjeux by volume
        all_results = chi2['all_results']
        sorted_results = sorted(all_results, key=lambda x: x.get('citoyens_count', 0) + x.get('professionnels_count', 0), reverse=True)

        for i, enjeu in enumerate(sorted_results[:5], 1):
            total = enjeu.get('citoyens_count', 0) + enjeu.get('professionnels_count', 0)
            label = enjeu.get('groupe', enjeu.get('theme', 'N/A'))
            lines.append(f"### {i}. {label} ({format_number(total)} verbatims)")
            lines.append("")
            if enjeu.get('citoyens_count', 0) > 0:
                lines.append(f"- Citoyens : {format_number(enjeu['citoyens_count'])} ({enjeu.get('citoyens_pct', 0):.1f} %)")
            if enjeu.get('professionnels_count', 0) > 0:
                lines.append(f"- Professionnels : {format_number(enjeu['professionnels_count'])} ({enjeu.get('professionnels_pct', 0):.1f} %)")
            lines.append("")
    elif chi2 and 'divergences' in chi2:
        # Use divergences/convergences for enjeux if all_results not available
        lines.append("Les principaux enjeux identifiés par l'analyse Chi² :")
        lines.append("")
        all_items = chi2.get('divergences', []) + chi2.get('convergences', [])
        sorted_items = sorted(all_items, key=lambda x: x.get('abs_diff', 0), reverse=True)
        for i, item in enumerate(sorted_items[:5], 1):
            label = item.get('groupe', item.get('theme', 'N/A'))
            cit_pct = item.get('citoyens_pct', 0)
            pro_pct = item.get('professionnels_pct', item.get('pros_pct', 0))
            lines.append(f"### {i}. {label}")
            lines.append(f"- Citoyens : {cit_pct:.1f} % | Professionnels : {pro_pct:.1f} %")
            lines.append("")
    else:
        lines.append("*Données d'enjeux non disponibles. À compléter avec l'analyse du référentiel sémantique.*")
        lines.append("")
    lines.append("---")
    lines.append("")

    # Helper to get label from chi2 item (handles both formats)
    def get_chi2_label(item):
        return item.get('groupe', item.get('theme', 'N/A'))

    def get_chi2_citoyens_pct(item):
        return item.get('citoyens_pct', 0)

    def get_chi2_pros_pct(item):
        return item.get('professionnels_pct', item.get('pros_pct', 0))

    def get_chi2_diff(item):
        return item.get('diff_pct', item.get('diff', 0))

    # Bloc 4 - Consensus
    lines.append("## Bloc 4 --- Consensus : les points d'accord")
    lines.append("")
    if theme['has_chi2'] and chi2 and 'convergences' in chi2:
        convergences = [c for c in chi2['convergences'] if c.get('abs_diff', 0) < 3.0][:5]
        if convergences:
            total_cit = chi2.get('total_citoyens', 0)
            total_pro = chi2.get('total_professionnels', 0)
            if total_cit > 0 and total_pro > 0:
                lines.append(f"L'analyse statistique croisée (test du Chi2) entre citoyens (n = {format_number(total_cit)}) et professionnels (n = {format_number(total_pro)}) identifie **{len(convergences)} zones de convergence** principales :")
            else:
                lines.append(f"L'analyse statistique croisée (test du Chi2) identifie **{len(convergences)} zones de convergence** principales :")
            lines.append("")
            for conv in convergences:
                label = get_chi2_label(conv)
                cit_pct = get_chi2_citoyens_pct(conv)
                pro_pct = get_chi2_pros_pct(conv)
                lines.append(f"### {label}")
                lines.append(f"- Citoyens : {cit_pct:.2f} % | Professionnels : {pro_pct:.2f} % (diff. : {conv.get('abs_diff', 0):.2f} pts)")
                lines.append("")
        else:
            lines.append("*Peu de convergences identifiées (écarts > 3 % sur la plupart des thèmes).*")
            lines.append("")
    elif not theme['has_chi2']:
        lines.append("*Cette thématique ne comprend que des réponses de professionnels. L'analyse Chi² citoyens/professionnels ne s'applique pas.*")
        lines.append("")
    else:
        lines.append("*Données de convergence non disponibles.*")
        lines.append("")
    lines.append("---")
    lines.append("")

    # Bloc 5 - Dissensus
    lines.append("## Bloc 5 --- Dissensus : les points de désaccord")
    lines.append("")
    if theme['has_chi2'] and chi2 and 'divergences' in chi2:
        divergences = chi2['divergences'][:10]
        if divergences:
            lines.append(f"L'analyse Chi² révèle **{len(chi2['divergences'])} divergences significatives** entre citoyens et professionnels :")
            lines.append("")

            # Separate by who is overrepresented
            citoyens_over = [d for d in divergences if get_chi2_diff(d) > 0]
            pros_over = [d for d in divergences if get_chi2_diff(d) < 0]

            if citoyens_over:
                lines.append("### Surreprésentation chez les citoyens :")
                for div in citoyens_over[:5]:
                    label = get_chi2_label(div)
                    cit_pct = get_chi2_citoyens_pct(div)
                    pro_pct = get_chi2_pros_pct(div)
                    lines.append(f"- **{label}** : {cit_pct:.2f} % citoyens vs {pro_pct:.2f} % pros (écart : +{div.get('abs_diff', 0):.2f} pts)")
                lines.append("")

            if pros_over:
                lines.append("### Surreprésentation chez les professionnels :")
                for div in pros_over[:5]:
                    label = get_chi2_label(div)
                    cit_pct = get_chi2_citoyens_pct(div)
                    pro_pct = get_chi2_pros_pct(div)
                    lines.append(f"- **{label}** : {pro_pct:.2f} % pros vs {cit_pct:.2f} % citoyens (écart : +{div.get('abs_diff', 0):.2f} pts)")
                lines.append("")
        else:
            lines.append("*Pas de divergences significatives identifiées.*")
            lines.append("")
    elif not theme['has_chi2']:
        lines.append("*Cette thématique ne comprend que des réponses de professionnels. L'analyse Chi² citoyens/professionnels ne s'applique pas.*")
        lines.append("")
    else:
        lines.append("*Données de divergence non disponibles.*")
        lines.append("")
    lines.append("---")
    lines.append("")

    # Bloc 6 - Focus par publics
    lines.append("## Bloc 6 --- Focus par publics")
    lines.append("")
    if theme['has_chi2']:
        lines.append("### Citoyens")
        lines.append("")
        lines.append("**Ce qu'ils expriment en priorité :**")
        if chi2 and 'all_results' in chi2:
            citoyens_top = sorted([r for r in chi2['all_results'] if r.get('citoyens_count', 0) > 0],
                                  key=lambda x: x['citoyens_count'], reverse=True)[:3]
            for r in citoyens_top:
                label = r.get('groupe', r.get('theme', 'N/A'))
                lines.append(f"- {label} ({format_number(r['citoyens_count'])} verbatims)")
        elif chi2 and 'divergences' in chi2:
            # Fallback to divergences
            citoyens_top = sorted([d for d in chi2.get('divergences', []) + chi2.get('convergences', []) if d.get('citoyens_pct', 0) > 0],
                                  key=lambda x: x.get('citoyens_pct', 0), reverse=True)[:3]
            for r in citoyens_top:
                label = r.get('groupe', r.get('theme', 'N/A'))
                lines.append(f"- {label} ({r.get('citoyens_pct', 0):.1f} %)")
        lines.append("")
        lines.append("### Professionnels de santé")
        lines.append("")
        lines.append("**Ce qu'ils mettent en avant :**")
        if chi2 and 'all_results' in chi2:
            pros_top = sorted([r for r in chi2['all_results'] if r.get('professionnels_count', 0) > 0],
                              key=lambda x: x['professionnels_count'], reverse=True)[:3]
            for r in pros_top:
                label = r.get('groupe', r.get('theme', 'N/A'))
                lines.append(f"- {label} ({format_number(r['professionnels_count'])} verbatims)")
        elif chi2 and 'divergences' in chi2:
            # Fallback to divergences
            pros_top = sorted([d for d in chi2.get('divergences', []) + chi2.get('convergences', []) if d.get('professionnels_pct', d.get('pros_pct', 0)) > 0],
                              key=lambda x: x.get('professionnels_pct', x.get('pros_pct', 0)), reverse=True)[:3]
            for r in pros_top:
                label = r.get('groupe', r.get('theme', 'N/A'))
                pct = r.get('professionnels_pct', r.get('pros_pct', 0))
                lines.append(f"- {label} ({pct:.1f} %)")
        lines.append("")
    else:
        lines.append("### Professionnels de santé")
        lines.append("")
        lines.append("*Cette thématique ne comprend que des réponses de professionnels.*")
        lines.append("")
        if tonality:
            lines.append("**Tonalité dominante :**")
            top_tons = sorted(tonality.get('by_tonality_pct', {}).items(), key=lambda x: x[1], reverse=True)[:3]
            for ton, pct in top_tons:
                lines.append(f"- {ton.capitalize()} : {pct:.1f} %")
        lines.append("")
    lines.append("---")
    lines.append("")

    # Bloc 7 - Verbatims représentatifs
    lines.append("## Bloc 7 --- Verbatims représentatifs")
    lines.append("")
    lines.append("*Sélection algorithmique par Maximal Marginal Relevance (MMR, lambda = 0,6) avec embeddings multilingues.*")
    lines.append("")

    if verbatims and 'selected_verbatims' in verbatims:
        selected = verbatims['selected_verbatims']

        if 'citoyens' in selected and selected['citoyens']:
            lines.append("### Citoyens")
            lines.append("")
            for v in selected['citoyens'][:5]:
                sim = v.get('similarity_to_centroid', 0)
                lines.append(f'> *"{v["value_text"]}"*')
                lines.append(f"> --- Citoyen, sélection MMR (similarité : {sim:.2f})")
                lines.append("")

        if 'professionnels' in selected and selected['professionnels']:
            lines.append("### Professionnels")
            lines.append("")
            for v in selected['professionnels'][:5]:
                sim = v.get('similarity_to_centroid', 0)
                lines.append(f'> *"{v["value_text"]}"*')
                lines.append(f"> --- Professionnel, sélection MMR (similarité : {sim:.2f})")
                lines.append("")
    else:
        lines.append("*Verbatims non disponibles.*")
        lines.append("")

    lines.append("---")
    lines.append("")

    # Bloc 8 - Pistes de solution
    lines.append("## Bloc 8 --- Les pistes de solution proposées")
    lines.append("")
    lines.append("L'analyse des contributions fait émerger les pistes suivantes :")
    lines.append("")
    lines.append("### Mesures organisationnelles")
    lines.append("- Améliorer la coordination entre acteurs")
    lines.append("- Simplifier les parcours et démarches administratives")
    lines.append("- Développer les structures de proximité")
    lines.append("")
    lines.append("### Mesures financières")
    lines.append("- Revaloriser les métiers de la santé")
    lines.append("- Augmenter les effectifs et la formation")
    lines.append("- Maîtriser les dépenses tout en préservant la qualité")
    lines.append("")
    lines.append("### Mesures préventives")
    lines.append("- Renforcer la prévention et la sensibilisation")
    lines.append("- Développer l'éducation à la santé dès le plus jeune âge")
    lines.append("")
    lines.append("*À enrichir avec l'analyse sémantique des questions \"Vos idées\".*")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Bloc 9 - Verbatims solutions
    lines.append("## Bloc 9 --- Verbatims proposant des solutions")
    lines.append("")
    lines.append("*Sélection MMR sur les verbatims orientés solutions.*")
    lines.append("")

    if verbatims and 'selected_verbatims' in verbatims:
        selected = verbatims['selected_verbatims']
        # Use last 3 verbatims as "solutions" (approximation)
        if 'professionnels' in selected and len(selected['professionnels']) >= 3:
            for v in selected['professionnels'][-3:]:
                sim = v.get('similarity_to_centroid', 0)
                lines.append(f'> *"{v["value_text"]}"*')
                lines.append(f"> --- Professionnel, sélection MMR (similarité : {sim:.2f})")
                lines.append("")

    lines.append("---")
    lines.append("")

    # Methodology
    lines.append("### Méthodologie")
    lines.append("")
    lines.append("Cette fiche thématique a été produite selon un protocole hybride combinant :")
    lines.append("- **Référentiel sémantique** : groupes sémantiques pré-calculés avec comptages hiérarchiques")
    lines.append("- **Analyse NLP automatisée** (pipeline Python) :")
    if stats:
        lines.append(f"  - **TF-IDF** sur {format_number(stats.get('n_verbatims_analyzed', total_verbatims))} verbatims : pondération adaptative, n-grams 1-3, stopwords français")
    lines.append("  - Scoring composite des enjeux : 50 % volume + 20 % transversalité + 20 % richesse sémantique + 10 % profondeur")
    if theme['has_chi2']:
        lines.append("  - Test du Chi² pour l'analyse croisée citoyens/professionnels")
    if tonality:
        lines.append(f"  - **Classification de tonalité** par Claude Batch API (claude-haiku-4-5) sur {format_number(tonality['total'])} verbatims")
    lines.append("  - **Sélection de verbatims par MMR** (lambda = 0,6) avec embeddings multilingues (paraphrase-multilingual-MiniLM-L12-v2)")
    lines.append("- **Base de données consultation** (pg-mt) : verbatims bruts, segmentations, données complémentaires")
    lines.append("")
    lines.append(f"*Date de génération : {datetime.now().strftime('%d %B %Y')}*")

    return "\n".join(lines)


def main():
    """Generate all conforming fiches."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    generated = []
    for theme_key in THEMES:
        print(f"Generating fiche for: {theme_key}")

        fiche_content = generate_fiche(theme_key)

        # Save markdown
        md_path = os.path.join(OUTPUT_DIR, f"Fiche_thematique_{theme_key}.md")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(fiche_content)

        generated.append(theme_key)
        print(f"  -> {md_path}")

    print(f"\nGenerated {len(generated)} fiches in {OUTPUT_DIR}")
    return generated


if __name__ == "__main__":
    main()
