# Claim index — LedgerStateFix

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, macros
`include/xrpl/protocol/detail/`, helpers as cited.
LedgerStateFix.cpp is the transactor file unless pathed.

| Claim | Citation; harness case | Status |
|---|---|---|
| Type 53, delegatable, fixNFTokenPageLinks, noPriv, required fix type, optional owner (A1) | transactions.macro:691-700; constants_single_fix_type | documented-only |
| Exactly one FixType nfTokenPageLink=1, Normal consequences (A1) | LedgerStateFix.h:30-34; constants_single_fix_type | verified |
| No AMM/account fix type; AMM rounding is a separate amendment (A1) | LedgerStateFix.h:30-32; features.macro:44; fix_type_two_invalid_no_amm_or_account_fix | verified |
| Field types UINT16/ACCOUNT/UINT256/ARRAY (A1) | sfields.macro:63,212-213,325,427 | documented-only |
| Feature default Supported yes DefaultYes (A1) | features.macro:68 | documented-only |
| Not pseudo: only Amendment/SetFee/UNLModify/ValidatorVote (A2) | src/libxrpl/protocol/STTx.cpp:840-844,868-878; not_pseudo_transaction | verified |
| Generic preflight feature gate temDISABLED first (A2,A3) | Transactor.h:412-434; feature_gate_before_type_preflight, feature_gate_blocks_valid_fix | verified |
| Default universal flag mask, non-universal temINVALID_FLAG (A2) | Transactor.cpp:303-306; TxFlags.h:60-63; nonuniversal_flag_invalid, universal_flags_allowed, flag_mask_after_feature_gate, flag_check_before_owner_check | verified |
| Generic preclaim seq/prior/sign/fee/permission before type preclaim (A2) | applySteps.cpp:172-234 | documented-only |
| Type 1 with owner passes preflight (A3) | LedgerStateFix.cpp:35-44; valid_fix_with_owner | verified |
| Type 1 missing owner temINVALID (A3) | LedgerStateFix.cpp:36-37; valid_fix_missing_owner_teminvalid | verified |
| Unknown types 0/2/200/65535 tefINVALID_LEDGER_FIX_TYPE (A3) | LedgerStateFix.cpp:40-41; fix_type_zero_invalid, fix_type_two_invalid_no_amm_or_account_fix, fix_type_200_invalid, fix_type_max_uint16_invalid, unknown_type_owner_presence_irrelevant | verified |
| Upstream error matrix disabled/flag/owner/type (A3) | src/test/app/FixNFTokenPageLinks_test.cpp:141-189 | documented-only |
| Preclaim owner exists tesSUCCESS (A4) | LedgerStateFix.cpp:60-65; preclaim_owner_exists | verified |
| Preclaim owner missing tecOBJECT_NOT_FOUND (A4) | LedgerStateFix.cpp:61-63; preclaim_owner_missing_object_not_found | verified |
| Preclaim unknown type tecINTERNAL defensive (A4) | LedgerStateFix.cpp:69-70; preclaim_unknown_type_internal_unreachable | verified |
| Third-party submitter allowed, no owner-auth branch (A4) | LedgerStateFix.cpp:55-71; src/test/app/FixNFTokenPageLinks_test.cpp:498,541; third_party_submitter_no_owner_auth_in_model | verified |
| Fee is one owner reserve increment (A5) | LedgerStateFix.cpp:47-53; Transactor.cpp:350-367; fee_is_owner_reserve_increment | verified |
| Fee ignores signer count, unlike default base fee (A5) | Transactor.cpp:331-344,350-367; fee_ignores_signer_count | verified |
| Fee below increment open ledger telINSUF_FEE_P (A5) | Transactor.cpp:380-441; fee_below_increment_open_ledger, fee_at_increment_ok, fee_sufficiency_only_open_ledger | verified |
| doApply repair true tesSUCCESS (A6) | LedgerStateFix.cpp:78-82; apply_repair_true_success | verified |
| doApply no repair tecFAILED_PROCESSING, healthy is tec failure (A6) | LedgerStateFix.cpp:79-80; NFTokenUtils.h:98-103; apply_no_repair_failed_processing | verified |
| doApply unknown type tecINTERNAL defensive (A6) | LedgerStateFix.cpp:85-86; apply_unknown_type_internal_unreachable | verified |
| ltNFTOKEN_PAGE 0x0050 shape (A6) | ledger_entries.macro:108-114 | documented-only |
| Keylets nftpage_min/max/page (A6) | src/libxrpl/protocol/Indexes.cpp:411-432; Indexes.h:252-256 | documented-only |
| Repair no pages returns false (A6) | NFTokenUtils.cpp:720-729; repair_no_pages_false | verified |
| Repair single last page healthy false, strips links (A6) | NFTokenUtils.cpp:731-747; repair_single_last_page_healthy_false, repair_single_last_page_strips_both_links, repair_single_last_page_strips_prev_only | verified |
| Repair first-page prev stripped (A6) | NFTokenUtils.cpp:749-756; repair_first_page_prev_stripped | verified |
| Repair healthy multi-page false (A6) | NFTokenUtils.cpp:758-833; repair_healthy_multipage_false | verified |
| Repair missing/wrong next and prev links fixed in walk (A6) | NFTokenUtils.cpp:758-790; repair_missing_next_link_fixed, repair_wrong_next_link_fixed, repair_missing_prev_link_fixed, repair_wrong_prev_link_fixed | verified |
| Repair last-page next stripped (A6) | NFTokenUtils.cpp:824-833; repair_last_page_next_stripped | verified |
| Repair final page moved to last index, tokens/prev kept, owner count unchanged (A6) | NFTokenUtils.cpp:792-822; repair_final_page_moved_to_last_index, repair_moved_page_keeps_prev_link, repair_single_nonlast_page_moved, owner_count_unchanged_by_repair_model | verified |
| Walk overwrites ghost prev before move; throw is defensive (A6) | NFTokenUtils.cpp:758-822; repair_walk_overwrites_ghost_prev_before_move | verified |
| Prevention on page removal and invariants gated on amendment (A6) | NFTokenUtils.cpp:471-507; InvariantCheck.cpp:1265-1279 | documented-only |
| Exact TER values (A8) | TER.h:52-57,87-114,166-187,244,286,310,326; exact_result_codes | verified |
