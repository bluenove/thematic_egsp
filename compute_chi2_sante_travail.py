#!/usr/bin/env python3
"""Calcul Chi² citoyens vs professionnels pour Santé au travail."""
import json
from pathlib import Path
from scipy.stats import chi2_contingency
import numpy as np

OUTPUT_DIR = Path("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/output/sante_travail_full")

# Données brutes extraites via MCP (178 groupes)
RAW_DATA = [
  {"segment": "citoyens", "groupe": "Conseil et accompagnement individualisés, personnalisés", "group_id": "777", "cnt": "6499"},
  {"segment": "professionnels", "groupe": "Le manque de moyens humains et financiers", "group_id": "640", "cnt": "2534"},
  {"segment": "citoyens", "groupe": "Augmenter le nombre de spécialistes (psychologues, psychiatres)", "group_id": "611", "cnt": "1940"},
  {"segment": "citoyens", "groupe": "Améliorer la prise en charge des troubles psychiques", "group_id": "615", "cnt": "1895"},
  {"segment": "citoyens", "groupe": "Sensibiliser dès le plus jeune âge (à l'école)", "group_id": "731", "cnt": "1684"},
  {"segment": "citoyens", "groupe": "Améliorer l'information et la sensibilisation du public", "group_id": "610", "cnt": "1660"},
  {"segment": "citoyens", "groupe": "Limiter l'accès aux écrans et réseaux sociaux", "group_id": "617", "cnt": "1489"},
  {"segment": "citoyens", "groupe": "Faciliter l'accès aux spécialistes santé mentale", "group_id": "823", "cnt": "1485"},
  {"segment": "citoyens", "groupe": "Améliorer les conditions de travail", "group_id": "616", "cnt": "1340"},
  {"segment": "professionnels", "groupe": "La lourdeur administrative et bureaucratie", "group_id": "605", "cnt": "1263"},
  {"segment": "citoyens", "groupe": "Rembourser les soins santé mentale", "group_id": "824", "cnt": "1235"},
  {"segment": "citoyens", "groupe": "Améliorer la détection des troubles santé mentale", "group_id": "614", "cnt": "1220"},
  {"segment": "citoyens", "groupe": "Former davantage les soignants à la santé mentale", "group_id": "622", "cnt": "1218"},
  {"segment": "citoyens", "groupe": "Incitation", "group_id": "781", "cnt": "1187"},
  {"segment": "citoyens", "groupe": "Augmenter les structures et capacités d'accueil", "group_id": "870", "cnt": "1153"},
  {"segment": "citoyens", "groupe": "Développer la prévention santé mentale", "group_id": "621", "cnt": "1129"},
  {"segment": "citoyens", "groupe": "Information", "group_id": "772", "cnt": "1098"},
  {"segment": "citoyens", "groupe": "Développer les espaces d'écoute", "group_id": "730", "cnt": "1059"},
  {"segment": "citoyens", "groupe": "Suivi et conseil pratique sportive", "group_id": "1310", "cnt": "1014"},
  {"segment": "citoyens", "groupe": "Développer une vraie politique santé mentale", "group_id": "737", "cnt": "1012"},
  {"segment": "citoyens", "groupe": "Réduire la charge mentale et le stress", "group_id": "970", "cnt": "971"},
  {"segment": "professionnels", "groupe": "Promotion activité physique et lutte sédentarité", "group_id": "830", "cnt": "965"},
  {"segment": "citoyens", "groupe": "Lutter contre la stigmatisation santé mentale", "group_id": "971", "cnt": "937"},
  {"segment": "citoyens", "groupe": "Promouvoir l'activité physique", "group_id": "608", "cnt": "883"},
  {"segment": "citoyens", "groupe": "Conseils et accompagnement", "group_id": "1399", "cnt": "865"},
  {"segment": "professionnels", "groupe": "Le manque de reconnaissance du métier", "group_id": "594", "cnt": "857"},
  {"segment": "citoyens", "groupe": "Rien, j'ai besoin de rien", "group_id": "773", "cnt": "781"},
  {"segment": "citoyens", "groupe": "Absence d'opinion / Je ne sais pas", "group_id": "721", "cnt": "757"},
  {"segment": "citoyens", "groupe": "Maintenir un climat social et économique sain", "group_id": "884", "cnt": "755"},
  {"segment": "professionnels", "groupe": "La rémunération insuffisante", "group_id": "596", "cnt": "752"},
  {"segment": "citoyens", "groupe": "Encourager le lien social", "group_id": "733", "cnt": "692"},
  {"segment": "citoyens", "groupe": "Conseils alimentaires, nutritionnels", "group_id": "1701", "cnt": "679"},
  {"segment": "professionnels", "groupe": "Les difficultés d'accès aux soins", "group_id": "600", "cnt": "674"},
  {"segment": "professionnels", "groupe": "Actions d'information et d'éducation patients", "group_id": "844", "cnt": "665"},
  {"segment": "professionnels", "groupe": "Le manque de temps et travail en urgence", "group_id": "604", "cnt": "623"},
  {"segment": "citoyens", "groupe": "Lutte contre le stress et l'anxiété", "group_id": "770", "cnt": "590"},
  {"segment": "citoyens", "groupe": "Plus de temps pour faire du sport", "group_id": "1202", "cnt": "578"},
  {"segment": "professionnels", "groupe": "La surcharge de travail", "group_id": "625", "cnt": "578"},
  {"segment": "citoyens", "groupe": "Lutte contre les addictions", "group_id": "771", "cnt": "561"},
  {"segment": "citoyens", "groupe": "Prévention, sensibilisation, dépistage", "group_id": "763", "cnt": "556"},
  {"segment": "citoyens", "groupe": "Promouvoir une qualité de vie saine", "group_id": "734", "cnt": "533"},
  {"segment": "citoyens", "groupe": "Aides financières ou accompagnement gratuit", "group_id": "1224", "cnt": "486"},
  {"segment": "professionnels", "groupe": "Les délais de prise en charge", "group_id": "597", "cnt": "481"},
  {"segment": "professionnels", "groupe": "Promotion alimentation équilibrée", "group_id": "837", "cnt": "472"},
  {"segment": "professionnels", "groupe": "Éducation thérapeutique (ETP)", "group_id": "834", "cnt": "472"},
  {"segment": "professionnels", "groupe": "Le manque de médecins généralistes", "group_id": "595", "cnt": "461"},
  {"segment": "citoyens", "groupe": "Lutter contre l'isolement", "group_id": "748", "cnt": "431"},
  {"segment": "citoyens", "groupe": "Conseils de mon médecin traitant", "group_id": "774", "cnt": "429"},
  {"segment": "citoyens", "groupe": "Promotion équilibre de vie", "group_id": "766", "cnt": "427"},
  {"segment": "citoyens", "groupe": "Lutte contre pollution et pesticides", "group_id": "1314", "cnt": "410"},
]

def main():
    print("=" * 60)
    print("  CALCUL CHI² — SANTÉ AU TRAVAIL")
    print("=" * 60)

    # Agréger par groupe (fusionner citoyens et pros)
    groups = {}
    for row in RAW_DATA:
        gid = row["group_id"]
        if gid not in groups:
            groups[gid] = {
                "groupe": row["groupe"],
                "group_id": gid,
                "citoyens": 0,
                "professionnels": 0
            }
        groups[gid][row["segment"]] = int(row["cnt"])

    # Calculer totaux
    total_citoyens = sum(g["citoyens"] for g in groups.values())
    total_pros = sum(g["professionnels"] for g in groups.values())
    total = total_citoyens + total_pros

    print(f"\n  Total citoyens: {total_citoyens}")
    print(f"  Total professionnels: {total_pros}")
    print(f"  Total global: {total}")

    # Calculer proportions et différences
    results = []
    for gid, g in groups.items():
        pct_cit = g["citoyens"] / total_citoyens * 100 if total_citoyens > 0 else 0
        pct_pro = g["professionnels"] / total_pros * 100 if total_pros > 0 else 0
        diff = pct_cit - pct_pro

        results.append({
            "groupe": g["groupe"],
            "group_id": gid,
            "citoyens_count": g["citoyens"],
            "professionnels_count": g["professionnels"],
            "citoyens_pct": round(pct_cit, 2),
            "professionnels_pct": round(pct_pro, 2),
            "diff_pct": round(diff, 2),
            "abs_diff": round(abs(diff), 2)
        })

    # Trier par différence absolue
    results.sort(key=lambda x: x["abs_diff"], reverse=True)

    # Identifier convergences et divergences
    SEUIL = 3.0  # % de différence
    convergences = [r for r in results if r["abs_diff"] < SEUIL and (r["citoyens_count"] + r["professionnels_count"]) >= 100]
    divergences = [r for r in results if r["abs_diff"] >= SEUIL]

    print(f"\n  Convergences (diff < {SEUIL}%): {len(convergences)}")
    print(f"  Divergences (diff >= {SEUIL}%): {len(divergences)}")

    # Top 10 divergences
    print(f"\n  Top 10 divergences:")
    for r in divergences[:10]:
        sign = "+" if r["diff_pct"] > 0 else ""
        dominant = "citoyens" if r["diff_pct"] > 0 else "pros"
        print(f"    {sign}{r['diff_pct']:+.1f}% [{dominant}] {r['groupe'][:60]}")

    # Top 10 convergences
    print(f"\n  Top 10 convergences (thèmes partagés):")
    convergences_sorted = sorted(convergences, key=lambda x: x["citoyens_count"] + x["professionnels_count"], reverse=True)
    for r in convergences_sorted[:10]:
        total_cnt = r["citoyens_count"] + r["professionnels_count"]
        print(f"    {r['abs_diff']:.1f}% diff (n={total_cnt}) {r['groupe'][:55]}")

    # Sauvegarder
    output = {
        "theme": "5_sante_travail",
        "total_citoyens": total_citoyens,
        "total_professionnels": total_pros,
        "seuil_divergence": SEUIL,
        "n_convergences": len(convergences),
        "n_divergences": len(divergences),
        "convergences": convergences_sorted[:20],
        "divergences": divergences[:20],
        "all_results": results[:50]
    }

    out_path = OUTPUT_DIR / "03_cross_segment.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"\n  Sauvegardé: {out_path}")


if __name__ == "__main__":
    main()
