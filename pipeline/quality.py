"""The "what's in the water" panel: one row per contaminant group for a system.

Each row combines whatever is on record for that group - violations, the lead
and PFAS results, and measured levels from routine testing - into one state:

  act      an open violation in the group, or lead above the action level
  watch    a violation in the recent window (now resolved), or PFOA/PFOS above 4 ppt
  ok       monitored, nothing on record
  unknown  no result on record (lead not reported, PFAS not in the testing round)

The state reflects current records only. Measured levels (2012-2019) are shown
beside it with their dates and never change the state on their own.

Group keys are the explainer slugs in site/src/lib/contaminants.ts; keep the
code lists here in step with the `codes` arrays there.
"""
from __future__ import annotations

SURFACE = {"SW", "SWP", "GU", "GUP"}

# slug -> (label, SDWIS contaminant / rule codes)
GROUPS: dict[str, tuple[str, set[str]]] = {
    "lead": ("Lead", {"5000", "5200", "1030"}),
    "pfas": ("PFAS (forever chemicals)", set()),
    "disinfection-byproducts": ("Disinfection byproducts", {"2950", "2456", "0400", "0600", "2920"}),
    "arsenic": ("Arsenic", {"1005"}),
    "nitrate": ("Nitrate", {"1040", "1038", "1041"}),
    "coliform": ("Bacteria (coliform, E. coli)", {"8000", "3100", "3014", "3013"}),
    "radionuclides": ("Radioactive elements", {"4010", "4000", "4006", "4020", "4030"}),
    "fluoride": ("Fluoride", {"1025"}),
    "surface-water-treatment": ("Filtration and disinfection", {"0200", "0300", "0500", "0800", "0100"}),
    "groundwater-rule": ("Well protection", {"0700"}),
}
CODE_TO_GROUP = {code: slug for slug, (_, codes) in GROUPS.items() for code in codes}
OTHER = "other"
OPEN = ("Unaddressed", "Addressed")


def panel(system: dict, viols: list[dict], levels: list[dict], pfas: list[dict], since: str) -> list[dict]:
    """system: flags row. viols: health-based violations, newest first (export shape).
    levels: measured-level entries for this system. pfas: detected-PFAS entries."""
    by_group: dict[str, list[dict]] = {}
    for v in viols:
        if v.get("paperwork"):
            continue
        if v.get("date", "") >= since or v.get("status") in OPEN:
            by_group.setdefault(CODE_TO_GROUP.get(v.get("code", ""), OTHER), []).append(v)
    lv_by_group: dict[str, list[dict]] = {}
    for lv in levels:
        lv_by_group.setdefault(lv["slug"], []).append({k: x for k, x in lv.items() if k != "slug"})

    rows = []
    src = system.get("src")
    for slug, (label, _) in GROUPS.items():
        vs = by_group.get(slug, [])
        row_levels = lv_by_group.get(slug, [])
        # Rules that only apply to one kind of source are hidden when irrelevant.
        if slug == "surface-water-treatment" and src not in SURFACE and not vs:
            continue
        if slug == "groundwater-rule" and src in ("SW", "SWP") and not vs:
            continue

        state = "ok"
        if slug == "lead":
            ppb = system.get("pb90_ppb")
            if ppb is None:
                state = "unknown"
            else:
                row_levels = [{"name": "90th-percentile home", "unit": "ppb", "limit": 15, "v": ppb,
                               "when": str(system.get("pb90_date") or "")[:7], "basis": "latest"}]
            if system.get("lead_over"):
                state = "act"
        elif slug == "pfas":
            if not system.get("pfas_tested"):
                state = "unknown"
            else:
                row_levels = [{"name": p["c"], "unit": "ppt", "limit": p.get("limit_ppt"), "v": p["max_ppt"],
                               "when": str(system.get("pfas_last_date") or "")[:4], "basis": "highest",
                               "hits": p["hits"], "n": p["n"]}
                              # chemicals with a federal limit first, then the rest; five at most
                              for p in sorted(pfas, key=lambda p: (p.get("limit_ppt") is None, -p["max_ppt"]))[:5]]
                if system.get("pfas_over"):
                    state = "watch"
        if vs:
            state = "act" if any(v.get("status") in OPEN for v in vs) else ("watch" if state != "act" else state)

        row = {"k": slug, "label": label, "state": state, "levels": row_levels}
        if vs:
            row["n"] = len(vs)
            row["open"] = sum(1 for v in vs if v.get("status") in OPEN)
            row["last"] = vs[0].get("date")
        if slug == "pfas" and system.get("pfas_tested"):
            row["detected"] = len(pfas)
        rows.append(row)

    vs = by_group.get(OTHER, [])
    if vs:
        rows.append({"k": OTHER, "label": "Other regulated contaminants",
                     "state": "act" if any(v.get("status") in OPEN for v in vs) else "watch",
                     "levels": [], "n": len(vs), "open": sum(1 for v in vs if v.get("status") in OPEN),
                     "last": vs[0].get("date"),
                     "names": sorted({v.get("what", "") for v in vs if v.get("what")})[:4]})
    return rows
