import json

with open("/Volumes/Extreme SSD/bluenove 2025/Recherche/test1102/referentiel_mutualite.json", "r") as f:
    ref = json.load(f)

target_ids = {341, 342, 420, 437, 439}
total_all = 0

for analysis in ref:
    aid = analysis["id"]
    if aid not in target_ids:
        continue
    
    titre = analysis.get("titre", "N/A")
    nb_valid = analysis.get("nombre_verbatims_valides", 0)
    contexts = analysis.get("contexts", [])
    ctx_names = [c.get("titre", "") for c in contexts]
    
    print(f"\n{'='*80}")
    print(f"ANALYSE {aid} — {titre}")
    print(f"Contexts: {ctx_names}")
    print(f"Verbatims validés total: {nb_valid}")
    print(f"{'='*80}")
    
    groups = analysis.get("groupes_semantiques", [])
    # Top-level groups (no parent)
    top_groups = [g for g in groups if g.get("parent_group_id") is None]
    top_groups.sort(key=lambda g: g.get("verbatims_valides_recursif", 0), reverse=True)
    
    analysis_total = 0
    for g in top_groups:
        vvr = g.get("verbatims_valides_recursif", 0)
        analysis_total += vvr
        children = g.get("children", [])
        children_sorted = sorted(children, key=lambda c: c.get("verbatims_valides_recursif", 0), reverse=True)
        print(f"\n  [{g['id']}] {g['titre']} — {vvr} verbatims validés récursifs")
        for c in children_sorted[:5]:
            cvvr = c.get("verbatims_valides_recursif", 0)
            print(f"      └─ {c['titre']} — {cvvr}")
    
    print(f"\n  TOTAL analyse {aid}: {analysis_total} verbatims")
    total_all += analysis_total

print(f"\n{'#'*80}")
print(f"TOTAL THÉMATIQUE ACCÈS AUX SOINS: {total_all} verbatims (somme récursive)")
