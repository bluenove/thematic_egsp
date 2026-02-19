"""QW6 — Extraction automatisée des données depuis les JSON de référence.

Extrait et structure les données du référentiel et du mapping pour un thème donné.
Produit: 01_extraction.json
"""
import json
from .config import load_referentiel, load_mapping, get_theme_info, get_referentiel_for_theme
from .utils import save_artefact, timer


def _extract_verbatims_segment(db_query_fn, context_ids, full_extraction=False, chunk_size=10000):
    """Extrait les verbatims d'un segment (citoyens ou pros).

    En mode full_extraction, récupère TOUS les verbatims par chunks.
    Sinon, échantillonne 200 verbatims aléatoirement.
    """
    cids = ",".join(str(c) for c in context_ids)
    if not cids:
        return []

    if not full_extraction:
        sql = f"""
            SELECT fd.id, fd.value_text, fd.context_id
            FROM analyse_formatteddata fd
            WHERE fd.context_id IN ({cids})
              AND fd.value_text IS NOT NULL
              AND LENGTH(fd.value_text) > 20
            ORDER BY RANDOM()
            LIMIT 200
        """
        return db_query_fn(sql)

    # Mode full extraction : récupérer tous les verbatims par chunks
    all_verbatims = []
    offset = 0
    while True:
        sql = f"""
            SELECT fd.id, fd.value_text, fd.context_id
            FROM analyse_formatteddata fd
            WHERE fd.context_id IN ({cids})
              AND fd.value_text IS NOT NULL
              AND LENGTH(TRIM(fd.value_text)) >= 5
            ORDER BY fd.id
            LIMIT {chunk_size} OFFSET {offset}
        """
        chunk = db_query_fn(sql)
        if not chunk:
            break
        all_verbatims.extend(chunk)
        offset += chunk_size
        if len(chunk) < chunk_size:
            break

    return all_verbatims


def run(cfg, theme_key, output_dir, db_query_fn=None, full_extraction=False):
    """Extrait les données pour un thème.

    db_query_fn: callable(sql) -> list[dict] pour interroger pg-mt.
                 Si None, seules les données du référentiel/mapping sont extraites.
    full_extraction: si True, extrait TOUS les verbatims (pas juste 200 samples).
    """
    mode_label = "EXHAUSTIVE" if full_extraction else "ÉCHANTILLON"
    with timer(f"STEP 1 — Extraction ({mode_label})"):
        mapping = load_mapping(cfg)
        referentiel = load_referentiel(cfg)
        theme_info = get_theme_info(mapping, theme_key)
        theme_analyses = get_referentiel_for_theme(referentiel, theme_info["all_analysis_ids"])

        # Volume total
        total_verbatims = 0
        all_groups = []
        for analysis in theme_analyses:
            for g in analysis.get("groupes_semantiques", []):
                vol = g.get("verbatims_valides_recursif", 0)
                total_verbatims += vol
                all_groups.append({
                    "group_id": g["id"],
                    "titre": g["titre"],
                    "volume": vol,
                    "analysis_id": analysis["id"],
                    "analysis_titre": analysis.get("titre", ""),
                    "children": g.get("children", []),
                })

        all_groups.sort(key=lambda x: x["volume"], reverse=True)

        # Volume par thématique (pour le rang)
        all_themes_volumes = {}
        for tk, tv in mapping["themes"].items():
            theme_info_tmp = get_theme_info(mapping, tk)
            analyses_tmp = get_referentiel_for_theme(referentiel, theme_info_tmp["all_analysis_ids"])
            vol = sum(
                g.get("verbatims_valides_recursif", 0)
                for a in analyses_tmp
                for g in a.get("groupes_semantiques", [])
            )
            all_themes_volumes[tk] = {"name": tv["name"], "volume": vol}

        # Trier par volume décroissant
        ranking = sorted(all_themes_volumes.items(), key=lambda x: x[1]["volume"], reverse=True)
        current_rank = next(i + 1 for i, (k, _) in enumerate(ranking) if k == theme_key)

        # Extraction verbatims depuis DB si disponible
        verbatims_sample = {}
        keywords_top = []

        if db_query_fn:
            # Top keywords
            aids = ",".join(str(a) for a in theme_info["all_analysis_ids"])
            sql_kw = f"""
                SELECT sk.text AS keyword, COUNT(*) AS cnt
                FROM analyse_semantickeyword sk
                JOIN analyse_semanticgroup sg ON sk.semantic_group_id = sg.id
                WHERE sg.semantic_analysis_id IN ({aids})
                GROUP BY sk.text
                ORDER BY COUNT(*) DESC
                LIMIT 20
            """
            keywords_top = db_query_fn(sql_kw)

            # Verbatims citoyens
            if theme_info["citoyens_context_ids"]:
                print(f"  Extraction citoyens ({'exhaustive' if full_extraction else 'sample 200'})...")
                verbatims_sample["citoyens"] = _extract_verbatims_segment(
                    db_query_fn, theme_info["citoyens_context_ids"], full_extraction
                )

            # Verbatims professionnels
            if theme_info["pros_context_ids"]:
                print(f"  Extraction professionnels ({'exhaustive' if full_extraction else 'sample 200'})...")
                verbatims_sample["professionnels"] = _extract_verbatims_segment(
                    db_query_fn, theme_info["pros_context_ids"], full_extraction
                )

        result = {
            "theme_key": theme_key,
            "theme_name": theme_info["name"],
            "all_context_ids": theme_info["all_context_ids"],
            "all_analysis_ids": theme_info["all_analysis_ids"],
            "citoyens_context_ids": theme_info["citoyens_context_ids"],
            "pros_context_ids": theme_info["pros_context_ids"],
            "total_verbatims": total_verbatims,
            "rank": current_rank,
            "total_themes": len(ranking),
            "ranking": [{"key": k, "name": v["name"], "volume": v["volume"]} for k, v in ranking],
            "groups": all_groups,
            "keywords_top": keywords_top,
            "verbatims_sample": verbatims_sample,
            "questions": theme_info["questions"],
            "extraction_mode": "full" if full_extraction else "sample",
        }

        n_verbatims = sum(len(v) for v in verbatims_sample.values())
        print(f"  Thème: {theme_info['name']}")
        print(f"  Volume référentiel: {total_verbatims} verbatims validés")
        print(f"  Rang: {current_rank}/{len(ranking)}")
        print(f"  Groupes sémantiques: {len(all_groups)}")
        print(f"  Keywords: {len(keywords_top)}")
        print(f"  Verbatims extraits: {n_verbatims} ({mode_label})")
        for public, vlist in verbatims_sample.items():
            print(f"    {public}: {len(vlist)}")

        # En mode full, sauvegarder les verbatims dans un fichier séparé (trop gros pour 01_extraction)
        if full_extraction and n_verbatims > 1000:
            from .utils import save_artefact as _save
            verbatims_path = Path(output_dir) / "01_verbatims_full.json"
            with open(verbatims_path, "w", encoding="utf-8") as f:
                json.dump(verbatims_sample, f, ensure_ascii=False)
            size_mb = verbatims_path.stat().st_size / 1024 / 1024
            print(f"  -> Verbatims complets sauvegardés: 01_verbatims_full.json ({size_mb:.1f} MB)")

            # Dans le résultat principal, ne garder qu'un résumé
            result["verbatims_full_path"] = "01_verbatims_full.json"
            result["verbatims_sample"] = {
                public: vlist[:50] for public, vlist in verbatims_sample.items()
            }
            result["verbatims_counts"] = {
                public: len(vlist) for public, vlist in verbatims_sample.items()
            }

        save_artefact(result, output_dir, "01_extraction.json")

        # Retourner le résultat avec TOUS les verbatims pour les steps suivants
        if full_extraction and n_verbatims > 1000:
            result["verbatims_sample"] = verbatims_sample

        return result
