#!/usr/bin/env python3
"""
Génère toutes les fiches thématiques avec BERTopic.
"""

import json
import os
from datetime import datetime

BASE_DIR = "/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102"

# Mapping des thématiques
THEMES = {
    "acces_soins": {
        "name": "Accès aux soins",
        "description": "Accès aux soins et accompagnement à tous les âges de la vie : disponibilité des professionnels, délais d'attente, couverture territoriale, reste à charge."
    },
    "prevention": {
        "name": "Prévention",
        "description": "Prévention et promotion de la santé : dépistage, éducation à la santé, vaccination, modes de vie sains, prévention des maladies chroniques."
    },
    "sante_travail": {
        "name": "Santé au travail",
        "description": "Conditions de travail, santé au travail, risques professionnels et prévention en milieu professionnel."
    },
    "financement": {
        "name": "Financement et épargne santé",
        "description": "Financement du système de santé, cotisations, épargne santé et répartition des ressources."
    },
    "efficience": {
        "name": "Efficience du système de santé",
        "description": "Optimisation des ressources, efficacité des soins, organisation du système de santé."
    },
    "sante_mentale": {
        "name": "Santé mentale",
        "description": "Bien-être psychologique, troubles mentaux, accès aux soins psychiatriques et psychologiques."
    },
    "gouvernance": {
        "name": "Gouvernance et organisation",
        "description": "Organisation du système de santé, gouvernance, coordination des acteurs et politiques de santé."
    },
    "environnement": {
        "name": "Santé et environnement",
        "description": "Liens entre environnement et santé, pollution, qualité de vie et prévention environnementale."
    },
    "innovation": {
        "name": "Innovation en santé",
        "description": "Nouvelles technologies, innovation médicale, transformation numérique du système de santé."
    },
    "conditions_travail": {
        "name": "Conditions de travail des professionnels",
        "description": "Conditions d'exercice des professionnels de santé, charge de travail, rémunération, reconnaissance.",
        "pros_only": True
    },
    "risques_prevoyance": {
        "name": "Risques, prévoyance et autonomie",
        "description": "Gestion des risques santé, prévoyance, perte d'autonomie et accompagnement.",
        "pros_only": True
    },
    "handicap": {
        "name": "Handicap",
        "description": "Prise en charge du handicap, accessibilité, inclusion et accompagnement.",
        "pros_only": True
    }
}


def load_bertopic_results(theme):
    """Charge les résultats BERTopic."""
    path = f"{BASE_DIR}/output/{theme}_full/bertopic_results.json"
    if theme == "gouvernance":
        path = f"{BASE_DIR}/output/{theme}_full/bertopic_v3_aggressive.json"

    if not os.path.exists(path):
        return None

    with open(path, 'r') as f:
        return json.load(f)


def load_tonality_stats(theme):
    """Charge les stats de tonalité."""
    path = f"{BASE_DIR}/output/{theme}/tonality_stats.json"
    if not os.path.exists(path):
        return None

    with open(path, 'r') as f:
        return json.load(f)


def format_topic_table(topics, max_topics=20):
    """Formate le tableau des topics."""
    lines = ["| # | Topic | Vb | % | Mots-clés |",
             "|---|-------|------|-----|-----------|"]

    for i, t in enumerate(topics[:max_topics]):
        kw = ", ".join(t['keywords'][:4])
        lines.append(f"| {t['id']} | - | {t['count']} | {t['percent']}% | {kw} |")

    return "\n".join(lines)


def format_tonality_table(stats):
    """Formate le tableau de tonalité."""
    if not stats:
        return "*Tonalité non disponible*"

    # Filtrer et trier les principales tonalités
    main_tonalities = ['revendicatif', 'constructif', 'factuel', 'indignation', 'témoignage vécu']
    pct = stats.get('by_tonality_pct', {})

    lines = ["| Tonalité | % |", "|----------|---|"]

    for t in main_tonalities:
        if t in pct:
            lines.append(f"| {t.capitalize()} | {pct[t]}% |")

    return "\n".join(lines)


def generate_fiche(theme, theme_info):
    """Génère une fiche thématique."""
    bertopic = load_bertopic_results(theme)
    tonality = load_tonality_stats(theme)

    if not bertopic:
        print(f"  SKIP: Pas de résultats BERTopic pour {theme}")
        return None

    # Construire la fiche
    md = []

    total_verbatims = bertopic.get('total_verbatims', bertopic.get('sample_size', 0))

    # En-tête
    md.append(f"# Fiche thématique : {theme_info['name']}")
    md.append("")
    md.append("**États Généraux de la Santé et de la Protection Sociale**")
    md.append(f"*Analyse de {total_verbatims:,} verbatims — Mutualité Française, 2024-2025*")
    md.append("")
    md.append("---")
    md.append("")

    # 1. Définition
    md.append("## 1. Définition et cadrage")
    md.append("")
    md.append(theme_info['description'])
    md.append("")
    if theme_info.get('pros_only'):
        md.append("**Note** : Cette thématique ne comprend que des réponses de professionnels.")
        md.append("")
    md.append("---")
    md.append("")

    # 2. Analyse quantitative
    md.append("## 2. Analyse quantitative")
    md.append("")
    md.append("### Volume")
    md.append("")
    md.append(f"- **Verbatims analysés** : {total_verbatims:,}")
    md.append(f"- **Échantillon BERTopic** : {bertopic['sample_size']:,}")
    md.append("")

    md.append("### Tonalité globale")
    md.append("")
    md.append(format_tonality_table(tonality))
    md.append("")
    md.append("---")
    md.append("")

    # 3. Topics découverts (BERTopic)
    md.append("## 3. Topics découverts (BERTopic)")
    md.append("")
    md.append(f"**Méthode** : HDBSCAN agressif (min_cluster_size=20)")
    md.append(f"- Topics identifiés : **{bertopic['n_topics']}**")
    md.append(f"- Topic 0 (principal) : **{bertopic['topics'][0]['percent']}%** des verbatims")
    md.append(f"- Outliers : {bertopic['outlier_percent']}%")
    md.append("")
    md.append("### Top 20 topics")
    md.append("")
    md.append(format_topic_table(bertopic['topics'], 20))
    md.append("")
    md.append("---")
    md.append("")

    # 4. Synthèse des enjeux
    md.append("## 4. Synthèse des enjeux")
    md.append("")
    md.append("### Enjeux majeurs identifiés par BERTopic")
    md.append("")
    for i, t in enumerate(bertopic['topics'][:5], 1):
        kw = ", ".join(t['keywords'][:5])
        md.append(f"{i}. **{kw}** ({t['count']} verbatims, {t['percent']}%)")
    md.append("")
    md.append("---")
    md.append("")

    # 5. Pistes de solution
    md.append("## 5. Pistes de solution")
    md.append("")
    md.append("*À compléter avec les verbatims proposant des solutions.*")
    md.append("")
    md.append("---")
    md.append("")

    # Méthodologie
    md.append("## Méthodologie")
    md.append("")
    md.append("### Pipeline NLP")
    md.append("")
    md.append("| Étape | Méthode | Résultat |")
    md.append("|-------|---------|----------|")
    md.append(f"| Extraction | MCP PostgreSQL | {total_verbatims:,} verbatims |")
    md.append(f"| BERTopic | HDBSCAN aggressive | {bertopic['n_topics']} topics |")
    if tonality:
        md.append(f"| Tonalité | Claude Haiku (batch) | {tonality['total']:,} analysés |")
    md.append("")
    md.append("### Sources")
    md.append("")
    md.append("- Base de données : `pg-mt` (consultation États Généraux)")
    md.append(f"- Thème : `{theme}`")
    md.append("")
    md.append("---")
    md.append("")
    md.append(f"*Fiche générée le {datetime.now().strftime('%d %B %Y')} — Pipeline BERTopic aggressive*")

    return "\n".join(md)


def main():
    print("="*60)
    print("GÉNÉRATION DES FICHES THÉMATIQUES")
    print("="*60)

    for theme, info in THEMES.items():
        print(f"\n{theme.upper()}")

        fiche = generate_fiche(theme, info)
        if not fiche:
            continue

        # Sauvegarder
        output_path = f"{BASE_DIR}/Fiche_thematique_{theme}_bertopic.md"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(fiche)

        print(f"  Sauvegardé: {output_path}")

    print("\n" + "="*60)
    print("TERMINÉ")
    print("="*60)


if __name__ == "__main__":
    main()
