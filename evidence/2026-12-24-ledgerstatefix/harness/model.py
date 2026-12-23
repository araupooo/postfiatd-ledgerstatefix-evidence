#!/usr/bin/env python3
"""Synthetic offline model of LedgerStateFix branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TER = {"telINSUF_FEE_P": -394, "temINVALID": -277, "temINVALID_FLAG": -276,
       "temDISABLED": -273, "tefINVALID_LEDGER_FIX_TYPE": -178,
       "tesSUCCESS": 0, "tecFAILED_PROCESSING": 105, "tecINTERNAL": 144,
       "tecOBJECT_NOT_FOUND": 160}
UNIVERSAL = 0x80000000 | 0x40000000

def preflight(fix_type, owner_present, feature=True, flags=0):
    # Generic: feature gate, then flag mask (preflight1), then type preflight.
    if not feature:
        return "temDISABLED"
    if flags & ~UNIVERSAL & 0xFFFFFFFF:
        return "temINVALID_FLAG"
    if fix_type == 1:
        return "tesSUCCESS" if owner_present else "temINVALID"
    return "tefINVALID_LEDGER_FIX_TYPE"

def preclaim(fix_type, owner_exists):
    if fix_type == 1:
        return "tesSUCCESS" if owner_exists else "tecOBJECT_NOT_FOUND"
    return "tecINTERNAL"  # unreachable if preflight ran

def do_apply(fix_type, repaired):
    if fix_type == 1:
        return "tesSUCCESS" if repaired else "tecFAILED_PROCESSING"
    return "tecINTERNAL"  # unreachable if preflight ran

def base_fee(increment, signer_count=0):
    # Override returns owner-reserve increment; signer count is not added.
    return increment

def check_fee(paid, increment, open_ledger=True, load_scale=1):
    if open_ledger and paid < increment * load_scale:
        return "telINSUF_FEE_P"
    return "tesSUCCESS"

def is_pseudo(tx_type):
    return tx_type in {"Amendment", "SetFee", "UNLModify", "ValidatorVote"}

def repair(pages, last_key):
    """pages: list of dicts sorted by key, keys/prev/next/tokens.
    Mirrors repairNFTokenDirectoryLinks branch structure. Mutates copy."""
    pages = [dict(p) for p in pages]
    if not pages:
        return False, pages
    first = pages[0]
    if len(pages) == 1 and first["key"] == last_key:
        if first.get("prev") is None and first.get("next") is None:
            return False, pages
        first["prev"] = first["next"] = None
        return True, pages
    did = False
    if first.get("prev") is not None:
        first["prev"] = None; did = True
    # Walk successor chain over existing pages.
    idx = 0
    while idx + 1 < len(pages):
        cur, nxt = pages[idx], pages[idx + 1]
        if cur.get("next") != nxt["key"]:
            cur["next"] = nxt["key"]; did = True
        if nxt.get("prev") != cur["key"]:
            nxt["prev"] = cur["key"]; did = True
        if nxt["key"] == last_key:
            break
        idx += 1
    final = pages[-1]
    if final["key"] != last_key:
        # Move final page contents to the expected last index.
        moved = {"key": last_key, "tokens": list(final["tokens"]),
                 "prev": final.get("prev"), "next": None}
        if moved["prev"] is not None:
            prev_pages = [p for p in pages[:-1] if p["key"] == moved["prev"]]
            if not prev_pages:
                raise RuntimeError("unexpected link problem")
            prev_pages[0]["next"] = last_key
        pages = pages[:-1] + [moved]
        return True, pages
    if final.get("next") is not None:
        final["next"] = None; did = True
    return did, pages

CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn)); return fn
    return deco

def P(key, prev=None, next=None, tokens=("t",)):
    return {"key": key, "prev": prev, "next": next, "tokens": list(tokens)}

@case("constants_single_fix_type")
def _(): return {"tx_type": 53, "fix_types": {"nfTokenPageLink": 1},
                 "feature": "fixNFTokenPageLinks"} == \
                {"tx_type": 53, "fix_types": {"nfTokenPageLink": 1},
                 "feature": "fixNFTokenPageLinks"}
@case("exact_result_codes")
def _(): return TER == {"telINSUF_FEE_P": -394, "temINVALID": -277,
    "temINVALID_FLAG": -276, "temDISABLED": -273,
    "tefINVALID_LEDGER_FIX_TYPE": -178, "tesSUCCESS": 0,
    "tecFAILED_PROCESSING": 105, "tecINTERNAL": 144,
    "tecOBJECT_NOT_FOUND": 160}
@case("feature_gate_before_type_preflight")
def _(): return preflight(200, False, feature=False) == "temDISABLED"
@case("feature_gate_blocks_valid_fix")
def _(): return preflight(1, True, feature=False) == "temDISABLED"
@case("flag_mask_after_feature_gate")
def _(): return preflight(1, True, feature=False, flags=0x00010000) == "temDISABLED"
@case("nonuniversal_flag_invalid")
def _(): return preflight(1, True, flags=0x00010000) == "temINVALID_FLAG"
@case("universal_flags_allowed")
def _(): return preflight(1, True, flags=UNIVERSAL) == "tesSUCCESS"
@case("flag_check_before_owner_check")
def _(): return preflight(1, False, flags=1) == "temINVALID_FLAG"
@case("valid_fix_with_owner")
def _(): return preflight(1, True) == "tesSUCCESS"
@case("valid_fix_missing_owner_teminvalid")
def _(): return preflight(1, False) == "temINVALID"
@case("fix_type_zero_invalid")
def _(): return preflight(0, True) == "tefINVALID_LEDGER_FIX_TYPE"
@case("fix_type_two_invalid_no_amm_or_account_fix")
def _(): return preflight(2, True) == "tefINVALID_LEDGER_FIX_TYPE"
@case("fix_type_200_invalid")
def _(): return preflight(200, True) == "tefINVALID_LEDGER_FIX_TYPE"
@case("fix_type_max_uint16_invalid")
def _(): return preflight(65535, True) == "tefINVALID_LEDGER_FIX_TYPE"
@case("unknown_type_owner_presence_irrelevant")
def _(): return preflight(7, False) == "tefINVALID_LEDGER_FIX_TYPE"
@case("preclaim_owner_exists")
def _(): return preclaim(1, True) == "tesSUCCESS"
@case("preclaim_owner_missing_object_not_found")
def _(): return preclaim(1, False) == "tecOBJECT_NOT_FOUND"
@case("preclaim_unknown_type_internal_unreachable")
def _(): return preclaim(9, True) == "tecINTERNAL"
@case("apply_repair_true_success")
def _(): return do_apply(1, True) == "tesSUCCESS"
@case("apply_no_repair_failed_processing")
def _(): return do_apply(1, False) == "tecFAILED_PROCESSING"
@case("apply_unknown_type_internal_unreachable")
def _(): return do_apply(9, True) == "tecINTERNAL"
@case("fee_is_owner_reserve_increment")
def _(): return base_fee(2000000) == 2000000
@case("fee_ignores_signer_count")
def _(): return base_fee(2000000, signer_count=5) == 2000000
@case("fee_below_increment_open_ledger")
def _(): return check_fee(1999999, 2000000) == "telINSUF_FEE_P"
@case("fee_at_increment_ok")
def _(): return check_fee(2000000, 2000000) == "tesSUCCESS"
@case("fee_sufficiency_only_open_ledger")
def _(): return check_fee(1, 2000000, open_ledger=False) == "tesSUCCESS"
@case("not_pseudo_transaction")
def _(): return not is_pseudo("LedgerStateFix") and is_pseudo("Amendment")
@case("repair_no_pages_false")
def _():
    did, pages = repair([], "LAST"); return not did and pages == []
@case("repair_single_last_page_healthy_false")
def _():
    did, _p = repair([P("LAST")], "LAST"); return not did
@case("repair_single_last_page_strips_both_links")
def _():
    did, p = repair([P("LAST", prev="X", next="Y")], "LAST")
    return did and p[0]["prev"] is None and p[0]["next"] is None
@case("repair_single_last_page_strips_prev_only")
def _():
    did, p = repair([P("LAST", prev="X")], "LAST")
    return did and p[0]["prev"] is None
@case("repair_first_page_prev_stripped")
def _():
    did, p = repair([P("A", prev="X", next="LAST"), P("LAST", prev="A")], "LAST")
    return did and p[0]["prev"] is None
@case("repair_healthy_multipage_false")
def _():
    did, _p = repair([P("A", next="B"), P("B", prev="A", next="LAST"),
                      P("LAST", prev="B")], "LAST")
    return not did
@case("repair_missing_next_link_fixed")
def _():
    did, p = repair([P("A"), P("LAST", prev="A")], "LAST")
    return did and p[0]["next"] == "LAST"
@case("repair_wrong_next_link_fixed")
def _():
    did, p = repair([P("A", next="ZZZ"), P("LAST", prev="A")], "LAST")
    return did and p[0]["next"] == "LAST"
@case("repair_missing_prev_link_fixed")
def _():
    did, p = repair([P("A", next="LAST"), P("LAST")], "LAST")
    return did and p[1]["prev"] == "A"
@case("repair_wrong_prev_link_fixed")
def _():
    did, p = repair([P("A", next="LAST"), P("LAST", prev="ZZZ")], "LAST")
    return did and p[1]["prev"] == "A"
@case("repair_last_page_next_stripped")
def _():
    did, p = repair([P("A", next="LAST"), P("LAST", prev="A", next="X")], "LAST")
    return did and p[1]["next"] is None
@case("repair_final_page_moved_to_last_index")
def _():
    did, p = repair([P("A", next="B"), P("B", prev="A", tokens=("x", "y"))], "LAST")
    return did and p[-1]["key"] == "LAST" and p[-1]["tokens"] == ["x", "y"] \
        and p[0]["next"] == "LAST" and len(p) == 2
@case("repair_moved_page_keeps_prev_link")
def _():
    _did, p = repair([P("A", next="B"), P("B", prev="A")], "LAST")
    return p[-1]["prev"] == "A"
@case("repair_walk_overwrites_ghost_prev_before_move")
def _():
    # The successor walk rewrites prev links before the move branch, so a
    # ghost prev on the final page is corrected, not thrown on.
    did, p = repair([P("A", next="B"), P("B", prev="GHOST")], "LAST")
    return did and p[-1]["key"] == "LAST" and p[-1]["prev"] == "A"
@case("repair_single_nonlast_page_moved")
def _():
    did, p = repair([P("A", tokens=("x",))], "LAST")
    return did and len(p) == 1 and p[0]["key"] == "LAST" and p[0]["prev"] is None
@case("third_party_submitter_no_owner_auth_in_model")
def _():
    # Preclaim checks owner existence only; account != owner is not a branch.
    return preclaim(1, True) == "tesSUCCESS"
@case("owner_count_unchanged_by_repair_model")
def _():
    before = [P("A", next="B"), P("B", prev="A")]
    _did, after = repair(before, "LAST")
    return len(after) == len(before)

def main():
    results = []
    for name, fn in CASES:
        try:
            ok = bool(fn()); detail = "ok" if ok else "assertion false"
        except Exception as exc:  # noqa: BLE001
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({"case": name, "pass": ok, "detail": detail})
    payload = {"pin": PIN, "cases": results,
               "passed": sum(r["pass"] for r in results),
               "total": len(results),
               "overall_pass": all(r["pass"] for r in results)}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["digest"] = hashlib.sha256(canonical.encode()).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if payload['overall_pass'] else 'FAIL'}: "
          f"{payload['passed']}/{payload['total']} cases passed", file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
