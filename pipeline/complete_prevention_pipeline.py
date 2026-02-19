#!/usr/bin/env python3
"""
Complète le pipeline Prévention : Chi² + Enjeux scoring depuis le référentiel.
"""
import json
import math
import sys
from pathlib import Path
from collections import Counter
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

OUTPUT_DIR = Path(__file__).parent.parent / "output" / "prevention_full"
PROJECT_ROOT = Path(__file__).parent.parent


def compute_chi2():
    """Calcule le Chi² croisé citoyens vs professionnels à partir des données DB."""
    from scipy.stats import chi2_contingency

    # Données extraites de la DB (query directe via MCP)
    # Chargées depuis le fichier pré-calculé
    chi2_data_path = OUTPUT_DIR / "chi2_raw_data.json"
    with open(chi2_data_path, "r", encoding="utf-8") as f:
        rows = json.load(f)

    # Organiser par segment
    citoyens_dist = {}
    pros_dist = {}
    group_names = {}

    for r in rows:
        gid = str(r["group_id"])
        group_names[gid] = r["groupe"]
        cnt = int(r["cnt"])
        if r["segment"] == "citoyens":
            citoyens_dist[gid] = cnt
        elif r["segment"] == "professionnels":
            pros_dist[gid] = cnt

    # Chi² global
    all_groups = sorted(set(list(citoyens_dist.keys()) + list(pros_dist.keys())))
    table = []
    for g in all_groups:
        table.append([citoyens_dist.get(g, 0), pros_dist.get(g, 0)])
    table = np.array(table)
    table = table[table.sum(axis=1) > 0]

    chi2, p_value, dof, expected = chi2_contingency(table)
    chi2_global = {
        "chi2": round(float(chi2), 4),
        "p_value": round(float(p_value), 6),
        "dof": int(dof),
        "significant": bool(p_value < 0.05),
    }
    print(f"  Chi² global: chi2={chi2_global['chi2']}, p={chi2_global['p_value']}, dof={chi2_global['dof']}")

    # Divergences par groupe
    total_cit = sum(citoyens_dist.values()) or 1
    total_pro = sum(pros_dist.values()) or 1
    divergences = []

    for gid in all_groups:
        cnt_c = citoyens_dist.get(gid, 0)
        cnt_p = pros_dist.get(gid, 0)
        pct_c = cnt_c / total_cit
        pct_p = cnt_p / total_pro
        diff = pct_c - pct_p

        divergences.append({
            "group_id": int(gid),
            "groupe": group_names.get(gid, "?"),
            "citoyens_count": cnt_c,
            "citoyens_pct": round(pct_c * 100, 2),
            "pros_count": cnt_p,
            "pros_pct": round(pct_p * 100, 2),
            "diff_pct": round(diff * 100, 2),
            "abs_diff": round(abs(diff) * 100, 2),
        })

    divergences.sort(key=lambda x: x["abs_diff"], reverse=True)

    convergences = [d for d in divergences if d["abs_diff"] < 3 and (d["citoyens_count"] + d["pros_count"]) > 10]
    strong_divergences = [d for d in divergences if d["abs_diff"] >= 3]

    print(f"  Groupes analysés: {len(divergences)}")
    print(f"  Convergences (diff < 3%): {len(convergences)}")
    print(f"  Divergences fortes (diff >= 3%): {len(strong_divergences)}")

    if strong_divergences[:5]:
        print(f"  Top 5 divergences:")
        for d in strong_divergences[:5]:
            print(f"    {d['groupe'][:60]:60s} cit={d['citoyens_pct']:5.1f}% pro={d['pros_pct']:5.1f}% diff={d['diff_pct']:+.1f}%")

    if convergences[:5]:
        print(f"  Top 5 convergences:")
        for c in convergences[:5]:
            print(f"    {c['groupe'][:60]:60s} cit={c['citoyens_pct']:5.1f}% pro={c['pros_pct']:5.1f}% diff={c['diff_pct']:+.1f}%")

    result = {
        "chi2_global": chi2_global,
        "total_citoyens": total_cit,
        "total_pros": total_pro,
        "all_distributions": divergences[:50],
        "convergences": convergences[:20],
        "strong_divergences": strong_divergences[:20],
    }

    out_path = OUTPUT_DIR / "03_cross_segment.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"  Sauvegardé: {out_path}")
    return result


def compute_enjeux_from_referentiel():
    """Charge le référentiel et calcule le scoring des enjeux pour Prévention."""
    from pipeline.config import load_config, load_referentiel, get_referentiel_for_theme

    cfg = load_config()
    referentiel = load_referentiel(cfg)

    analysis_ids = [373, 374, 417, 437]
    theme_analyses = get_referentiel_for_theme(referentiel, analysis_ids)

    print(f"\n  Analyses du référentiel pour Prévention: {len(theme_analyses)}")
    for a in theme_analyses:
        n_groups = len(a.get("groupes_semantiques", []))
        print(f"    ID {a['id']}: {n_groups} groupes sémantiques")

    # Extraire les groupes de niveau 1 (top-level)
    groups = []
    for a in theme_analyses:
        for sg in a.get("groupes_semantiques", []):
            groups.append({
                "group_id": sg["id"],
                "titre": sg.get("titre", sg.get("name", "?")),
                "volume": sg.get("verbatims_valides_recursif", sg.get("validated_count", 0)),
                "analysis_id": a["id"],
                "children": sg.get("children", []),
            })

    print(f"  Total groupes de niveau 1: {len(groups)}")

    # Scoring composite
    weights = cfg["analysis"]["enjeux_scoring"]["weights"]
    max_volume = max(g["volume"] for g in groups) if groups else 1
    n_analyses = len(theme_analyses) if theme_analyses else 1

    scored = []
    for g in groups:
        vol_norm = g["volume"] / max_volume if max_volume > 0 else 0

        # Transversalité : cherche récursivement dans les groupes
        analysis_ids_present = set()
        def _find_group(groups_list, target_id):
            for sg in groups_list:
                if sg["id"] == target_id:
                    return True
                if _find_group(sg.get("children", []), target_id):
                    return True
            return False
        for a in theme_analyses:
            if _find_group(a.get("groupes_semantiques", []), g["group_id"]):
                analysis_ids_present.add(a["id"])
        transv = len(analysis_ids_present) / n_analyses if n_analyses > 0 else 0

        # Richesse sémantique
        n_children = len(g.get("children", []))
        max_children = max(len(gg.get("children", [])) for gg in groups) if groups else 1
        richesse = n_children / max_children if max_children > 0 else 0

        # Profondeur
        def _depth(children, d=0):
            if not children:
                return d
            return max(_depth(c.get("children", []), d + 1) for c in children)
        depth = _depth(g.get("children", []))
        max_depth = max(_depth(gg.get("children", [])) for gg in groups) if groups else 1
        prof = depth / max_depth if max_depth > 0 else 0

        score = (
            weights["volume"] * vol_norm +
            weights["transversalite"] * transv +
            weights["richesse_semantique"] * richesse +
            weights["profondeur"] * prof
        )

        scored.append({
            "group_id": g["group_id"],
            "titre": g["titre"],
            "volume": g["volume"],
            "analysis_id": g["analysis_id"],
            "score_composite": round(score, 4),
            "detail": {
                "volume_norm": round(vol_norm, 4),
                "transversalite": round(transv, 1),
                "richesse_semantique": round(richesse, 1),
                "profondeur": round(prof, 1),
            }
        })

    scored.sort(key=lambda x: x["score_composite"], reverse=True)

    print(f"\n  Top 10 enjeux:")
    for e in scored[:10]:
        print(f"    {e['score_composite']:.3f} | {e['titre'][:70]} ({e['volume']} vb)")

    return scored


def update_statistics():
    """Met à jour 02_statistics.json avec les enjeux scorés."""
    stats_path = OUTPUT_DIR / "02_statistics.json"
    with open(stats_path, "r", encoding="utf-8") as f:
        stats = json.load(f)

    enjeux = compute_enjeux_from_referentiel()
    stats["enjeux_scored"] = enjeux

    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(f"\n  02_statistics.json mis à jour avec {len(enjeux)} enjeux")


def main():
    print("=" * 60)
    print("  COMPLÉTION PIPELINE PRÉVENTION")
    print("=" * 60)

    # 1. Chi²
    print("\n--- STEP 3: Chi² croisé citoyens vs professionnels ---")
    compute_chi2()

    # 2. Enjeux scoring
    print("\n--- STEP 2 (complément): Scoring des enjeux ---")
    update_statistics()

    print(f"\n{'=' * 60}")
    print("  Pipeline Prévention complet !")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
