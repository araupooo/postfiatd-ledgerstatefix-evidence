# Postfiatd LedgerStateFix evidence pack

Pinned postfiatd commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. All citations
are file:line in that pinned tree, verified by reading the
local checkout. Labels: [FAKTA] = directly in cited source;
[ESTIMASI] = modelled number, never a measurement;
[ANALISIS] = interpretation. Harness cases are named in
INDEX.md; the harness is a synthetic offline model and does
not execute postfiatd code.

Path shorthand: transactors `src/xrpld/app/tx/detail/`,
protocol `include/xrpl/protocol/`, macros
`include/xrpl/protocol/detail/`, protocol sources
`src/libxrpl/protocol/`, tests `src/test/`.
`LedgerStateFix.cpp` below is
`src/xrpld/app/tx/detail/LedgerStateFix.cpp` (89 lines) and
`NFTokenUtils.cpp` is
`src/xrpld/app/tx/detail/NFTokenUtils.cpp` unless a path
is given.

## A1. One fix type only; no AMM or account fix type

[FAKTA] `ttLEDGER_STATE_FIX` is transaction type 53,
`Delegation::delegatable`, gated on `fixNFTokenPageLinks`,
privilege `noPriv`, fields `{sfLedgerFixType, soeREQUIRED}`
and `{sfOwner, soeOPTIONAL}` (transactions.macro:691-700).
The macro comment is "This transaction type fixes a
problem in the ledger state" (transactions.macro:690).

[FAKTA] The `FixType` enum has exactly one enumerator,
`nfTokenPageLink = 1` (LedgerStateFix.h:30-32), and
`ConsequencesFactory` is `Normal` (LedgerStateFix.h:34).
A search of `src/` and `include/` at the pin finds
`FixType::` only in the three switches in
LedgerStateFix.cpp:35, :60 and :78, each with the single
`nfTokenPageLink` case. There is no AMM-rounding fix type
and no account fix type in this transaction: AMM rounding
fixes are separate amendments, e.g.
`AMMClawbackRounding` (features.macro:44), not
LedgerStateFix types. Any `sfLedgerFixType` value other
than 1 is an unknown fix type (A3).

[FAKTA] Field types (sfields.macro): `sfLedgerFixType`
UINT16 field 21 (:63); `sfOwner` ACCOUNT field 2 (:325);
`sfPreviousPageMin` UINT256 26 and `sfNextPageMin` UINT256
27 (:212-213); `sfNFTokens` ARRAY 10 (:427).
`sfOwner` is optional in the macro but conditionally
required by preflight for fix type 1 (A3), so "missing
field" has two layers: a missing `sfLedgerFixType` fails
required-field parsing before the transactor, while a
missing `sfOwner` reaches preflight and returns temINVALID.

[FAKTA] Feature default: `fixNFTokenPageLinks`
Supported::yes, VoteBehavior::DefaultYes
(features.macro:68). DefaultYes is the voting default,
not enablement state on any given ledger.

## A2. Not a pseudo-transaction; no signature/fee exemption

[FAKTA] `isPseudoTx` returns true only for `ttAMENDMENT`,
`ttFEE`, `ttUNL_MODIFY` and `ttVALIDATOR_VOTE`
(src/libxrpl/protocol/STTx.cpp:868-878).
LedgerStateFix is not in that list, and
`passesLocalChecks` rejects pseudo-transactions with
"Cannot submit pseudo transactions."
(src/libxrpl/protocol/STTx.cpp:840-844) — that rejection
does not apply to LedgerStateFix. It is an ordinary
signed, fee-paying transaction submitted by a real
account (`sfAccount`); the test helper builds it with a
submitting account, fix type and owner
(src/test/jtx/impl/ledgerStateFixes.cpp:35-44, comment
"acct pays fee").

[FAKTA] Generic preflight order (Transactor.h:412-434):
transaction feature lookup first — feature present and
not enabled returns temDISABLED before anything else —
then checkExtraFeatures (temDISABLED), preflight1 with
the type's flag mask, the type's own preflight,
preflight2 (signature validity), preflightSigValidated.
LedgerStateFix does not override `getFlagsMask`, so the
default `tfUniversalMask` applies
(Transactor.cpp:303-306; TxFlags.h:60-63: universal flags
tfFullyCanonicalSig 0x80000000 and tfInnerBatchTxn
0x40000000). Any non-universal flag is therefore
temINVALID_FLAG in preflight1, before the type preflight
sees the fix type or owner.

[FAKTA] Generic preclaim order (applySteps.cpp:172-234):
for a non-zero account, checkSeqProxy,
checkPriorTxAndLastLedger, checkSign, then checkFee and
checkPermission, then the type's preclaim. Signature and
fee checks are not exempted: checkSign precedes checkFee
so a fee is not claimed before the signature is verified
(applySteps.cpp:180-186 comment). Because the type is
delegatable (A1), checkPermission can apply when
`sfDelegate` is present (Transactor.cpp:315-324).

[ANALISIS] Calling LedgerStateFix a "pseudo-transaction"
is a category error at this pin: it repairs ledger state
like a maintenance operation, but it travels the full
ordinary transactor path, pays an unusually large fee
(A5), and can be submitted by any account for any owner
(A4). The only pseudo-transactions are the four
validator-generated types above.

## A3. Preflight: exact branch order

[FAKTA] `LedgerStateFix::preflight`
(LedgerStateFix.cpp:30-45) switches on
`ctx.tx[sfLedgerFixType]`:

1. `nfTokenPageLink` (1): if `sfOwner` is not present,
   return temINVALID (:35-38); otherwise fall through.
2. default (every other value, including 0, 2 and 200):
   return tefINVALID_LEDGER_FIX_TYPE (:40-41).
3. Otherwise return tesSUCCESS (:44).

[FAKTA] Branch-order consequences: the feature gate
(temDISABLED) and flag mask (temINVALID_FLAG) fire before
both branches (A2), so with `fixNFTokenPageLinks` not
enabled even an unknown fix type returns temDISABLED, not
tefINVALID_LEDGER_FIX_TYPE. Inside the type preflight,
unknown-type and missing-owner are disjoint: an unknown
type returns tefINVALID_LEDGER_FIX_TYPE whether or not
`sfOwner` is present, and temINVALID is reachable only
for type 1 without owner. The upstream test pins exactly
this matrix: amendment off temDISABLED, invalid flag
temINVALID_FLAG, missing owner temINVALID, fix types 0
and 200 tefINVALID_LEDGER_FIX_TYPE
(src/test/app/FixNFTokenPageLinks_test.cpp:141-189).

## A4. Preclaim: owner existence only

[FAKTA] `LedgerStateFix::preclaim`
(LedgerStateFix.cpp:55-71): for `nfTokenPageLink`, read
`keylet::account(owner)`; if absent return
tecOBJECT_NOT_FOUND (:60-63), else tesSUCCESS (:65).
Any other fix type falls past the switch to tecINTERNAL
(:69-70), with the comment that preflight is supposed to
verify only valid fix types reach preclaim — that branch
is defensive and unreachable through the generic path.

[FAKTA] Nothing else is checked in preclaim: no
requirement that the submitting account equal `sfOwner`,
no NFTokenPage existence check, no directory-health
check. A third party may pay to repair another account's
directory; the upstream test submits fixes from a
different account than the owner
(src/test/app/FixNFTokenPageLinks_test.cpp:498, :541).
Nonexistent owner is tecOBJECT_NOT_FOUND, but an existing
owner with no NFToken pages passes preclaim and fails
later in doApply (A6).

## A5. Fee: one owner reserve, signer count ignored

[FAKTA] `calculateBaseFee` (LedgerStateFix.cpp:47-53)
returns `calculateOwnerReserveFee(view, tx)`, with the
comment that the fee is one owner reserve, like
AccountDelete. `calculateOwnerReserveFee`
(Transactor.cpp:350-367) returns `view.fees().increment`
and asserts the increment is more than 100x the base fee.
Unlike the default `calculateBaseFee`
(Transactor.cpp:331-344), which adds one base fee per
signer, the override ignores signer count entirely:
multisigning does not raise the required fee.

[FAKTA] checkFee (Transactor.cpp:380-441) then applies
generically: non-native fee temBAD_FEE; on an open ledger
a fee below the load-scaled minimum is telINSUF_FEE_P
(:400-413); balance below the fee is tecINSUFF_FEE on a
closed ledger with non-zero balance, else terINSUF_FEE_B
(:428-438). The upstream test confirms a default-fee
submission fails telINSUF_FEE_P and the working fee is
`drops(env.current()->fees().increment)`
(src/test/app/FixNFTokenPageLinks_test.cpp:145-167).

[ESTIMASI] At an illustrative increment of 2,000,000
drops the required fee is 2,000,000 drops regardless of
signer count; the harness pins this arithmetic with that
illustrative value, it is not a measured network fee.

## A6. doApply and the repair helper

[FAKTA] `doApply` (LedgerStateFix.cpp:73-87): for
`nfTokenPageLink`, call
`nft::repairNFTokenDirectoryLinks(view(), ctx_.tx[sfOwner])`;
false returns tecFAILED_PROCESSING (:78-80), true
returns tesSUCCESS (:82). Other types fall through to
tecINTERNAL (:85-86), defensive as in preclaim. The
helper contract is "Returns true if a repair took place,
otherwise false" (NFTokenUtils.h:98-103).

[ANALISIS] The central semantic: a healthy directory is
a tec failure, not a no-op success. No pages, one healthy
page, and many healthy pages all return
tecFAILED_PROCESSING, and because it is a tec code the
fee is claimed. The upstream test pins all three shapes
(src/test/app/FixNFTokenPageLinks_test.cpp:203-240).
Submitting this transaction speculatively therefore
burns one owner reserve whenever there was nothing to
repair.

[FAKTA] Ledger entry touched: `ltNFTOKEN_PAGE` 0x0050
with optional `sfPreviousPageMin` / `sfNextPageMin`,
required `sfNFTokens`, `sfPreviousTxnID`,
`sfPreviousTxnLgrSeq` (ledger_entries.macro:108-114).
Keylets: `keylet::nftpage_min(owner)` is the owner bytes
padded to 32 (src/libxrpl/protocol/Indexes.cpp:411-416);
`keylet::nftpage_max(owner)` overlays the owner on
`nft::pageMask` (:419-425); `keylet::nftpage(k, token)`
combines the owner part of a page key with the token part
(:427-432). Declarations Indexes.h:252-256. The account
root itself is read in preclaim but not modified by the
repair; owner count is not adjusted anywhere in the
repair helper.

[FAKTA] `repairNFTokenDirectoryLinks`
(NFTokenUtils.cpp:716-834), exact branch order:

1. Find the first page at or after `nftpage_min` up to
   `nftpage_max` via `view.succ` (:720-726). No page:
   return false (:728-729).
2. Single page whose key is the last-page key: strip
   `sfPreviousPageMin` and/or `sfNextPageMin` if present,
   update, return true; if neither present return false
   (:731-747).
3. Multi-page: strip a previous link on the first page
   if present (:749-756).
4. Walk successors: for each adjacent pair, set the
   current page's `sfNextPageMin` to the next page's key
   and the next page's `sfPreviousPageMin` to the current
   key whenever missing or wrong, updating each changed
   page (:758-790); stop at the last-page key.
5. If the walk ends without reaching the last-page key,
   the final page has the wrong index: create a page at
   the last key, copy `sfNFTokens` and the previous link,
   fix the new previous page's next link (throwing
   std::runtime_error if that previous page cannot be
   found), erase the old final page, insert the new one,
   return true (:792-822). The comment notes owner count
   needs no change because one page replaces another.
6. Otherwise strip a next link on the last page if
   present and return whether anything changed
   (:824-833).

[ANALISIS] The throw in step 5 is defensive: the step-4
walk rewrites previous links to the actual predecessor
before the move branch, so a ghost previous link on the
final page is corrected by the walk rather than reaching
the throw. The harness models this ordering explicitly.

[FAKTA] Related prevention, distinct from repair: with
`fixNFTokenPageLinks` enabled, page removal in
NFTokenUtils.cpp:471-507 moves the previous page's
contents into an emptied last page instead of deleting
the last page, and invariant checks reject a deleted
final page or lost next link only when the amendment is
enabled (InvariantCheck.cpp:1265-1279). The amendment
both prevents new link breakage and enables the repair
transaction for pre-existing breakage.

## A7. Negative-case summary

[FAKTA] Amendment not enabled: temDISABLED, before flag,
fix-type and owner checks (A2, A3). Non-universal flag:
temINVALID_FLAG. Unknown fix type (0, 2, 200, 65535):
tefINVALID_LEDGER_FIX_TYPE, regardless of owner presence.
Type 1 without `sfOwner`: temINVALID. Missing
`sfLedgerFixType`: required-field parse failure before
the transactor (A1). Nonexistent owner:
tecOBJECT_NOT_FOUND at preclaim. Existing owner, nothing
to repair (no pages / healthy single page / healthy
multi-page): tecFAILED_PROCESSING at doApply, fee
claimed. Fee below one owner reserve on an open ledger:
telINSUF_FEE_P. Unknown type reaching preclaim/doApply:
tecINTERNAL, defensive and unreachable via preflight.
Pseudo-transaction submission rejection does not apply:
LedgerStateFix is not a pseudo-transaction (A2).

## A8. Exact result codes

[FAKTA] TER.h: telINSUF_FEE_P -394 (:52-57 sequential
from telLOCAL_ERROR -399), temINVALID -277,
temINVALID_FLAG -276, temDISABLED -273 (:87-114
sequential from temMALFORMED -299),
tefINVALID_LEDGER_FIX_TYPE -178 (:166-187 sequential from
tefFAILURE -199), tesSUCCESS 0 (:244),
tecFAILED_PROCESSING 105 (:286), tecINTERNAL 144 (:310),
tecOBJECT_NOT_FOUND 160 (:326). Harness case
exact_result_codes pins these.

## What this does not prove

- The harness is a synthetic model of the cited branches;
  it does not compile or execute postfiatd and does not
  prove the pinned tree builds or that a live ledger
  contains a broken NFToken directory.
- Page-key arithmetic (pageMask layout, successor search
  in the ledger trie) is documented from call sites; the
  model uses symbolic page keys.
- Fee load scaling, reserve schedule values and
  invariant-check internals are documented from call
  sites, not modelled.
- Whether any real account currently needs this repair,
  and amendment enablement on any network, are not
  assessed.
- Line citations are for the pinned commit only; other
  commits may differ.
