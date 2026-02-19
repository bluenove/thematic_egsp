"""QW2 — Analyse chi² croisée citoyens vs professionnels.

Compare les distributions de groupes sémantiques entre segments.
Produit: 03_cross_segment.json
"""
from collections import defaultdict
from .utils import save_artefact, timer


def _chi2_test(observed_citoyens, observed_pros):
    """Test chi² simplifié pour comparer deux distributions."""
    from scipy.stats import chi2_contingency
    import numpy as np

    # Construire la table de contingence
    all_groups = sorted(set(list(observed_citoyens.keys()) + list(observed_pros.keys())))
    if len(all_groups) < 2:
        return None

    table = []
    for g in all_groups:
        table.append([observed_citoyens.get(g, 0), observed_pros.get(g, 0)])

    table = np.array(table)
    # Filtrer les lignes avec uniquement des zéros
    table = table[table.sum(axis=1) > 0]
    if table.shape[0] < 2:
        return None

    try:
        chi2, p_value, dof, expected = chi2_contingency(table)
        return {
            "chi2": round(float(chi2), 4),
            "p_value": round(float(p_value), 6),
            "dof": int(dof),
            "significant": bool(p_value < 0.05),
        }
    except Exception:
        return None


def run(cfg, theme_key, output_dir, extraction_data, db_query_fn=None):
    with timer("STEP 3 — Cross-segment analysis (Chi²)"):
        analysis_ids = extraction_data["all_analysis_ids"]

        if not db_query_fn:
            print("  SKIP: pas de connexion DB, chi² impossible")
            result = {"status": "skipped", "reason": "no_db_connection"}
            save_artefact(result, output_dir, "03_cross_segment.json")
            return result

        aids = ",".join(str(a) for a in analysis_ids)

        # Distribution par segment et groupe sémantique
        sql = f"""
            SELECT
                CASE
                    WHEN fd.context_id BETWEEN 344 AND 397 THEN 'citoyens'
                    WHEN fd.context_id BETWEEN 398 AND 440 THEN 'professionnels'
                    ELSE 'autre'
                END AS segment,
                sg.name AS groupe,
                sg.id AS group_id,
                COUNT(vfd.id) AS cnt
            FROM analyse_semanticgroup_validated_formatted_data vfd
            JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
            JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
            WHERE sg.semantic_analysis_id IN ({aids})
            GROUP BY segment, sg.name, sg.id
            ORDER BY cnt DESC
        """
        rows = db_query_fn(sql)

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
        chi2_global = _chi2_test(citoyens_dist, pros_dist)
        print(f"  Chi² global: {chi2_global}")

        # Identifier les différences par groupe
        divergences = []
        total_cit = sum(citoyens_dist.values()) or 1
        total_pro = sum(pros_dist.values()) or 1

        for gid in set(list(citoyens_dist.keys()) + list(pros_dist.keys())):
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

        # Top convergences (faible diff) et divergences (forte diff)
        convergences = [d for d in divergences if d["abs_diff"] < 3 and (d["citoyens_count"] + d["pros_count"]) > 10]
        strong_divergences = [d for d in divergences if d["abs_diff"] >= 3]

        print(f"  Groupes analysés: {len(divergences)}")
        print(f"  Convergences (diff < 3%): {len(convergences)}")
        print(f"  Divergences fortes (diff >= 3%): {len(strong_divergences)}")
        if strong_divergences:
            print(f"  Top divergence: {strong_divergences[0]['groupe']} (diff={strong_divergences[0]['diff_pct']}%)")

        result = {
            "chi2_global": chi2_global,
            "total_citoyens": total_cit,
            "total_pros": total_pro,
            "all_distributions": divergences[:50],
            "convergences": convergences[:20],
            "strong_divergences": strong_divergences[:20],
        }

        save_artefact(result, output_dir, "03_cross_segment.json")
        return result
