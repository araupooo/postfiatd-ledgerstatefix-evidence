# Postfiatd LedgerStateFix evidence pack

LedgerStateFix rules at a pinned commit: the single
nfTokenPageLink fix type, preflight/preclaim/doApply
validation and branch order, NFTokenPage ledger entries
and keylets, the fixNFTokenPageLinks feature gate,
generic transactor order, the owner-reserve fee, exact
result codes, and negative cases including unknown fix
type, missing owner, nonexistent owner, healthy
directory, insufficient fee and amendment-blocked
submission. LedgerStateFix is an ordinary signed,
fee-paying transaction, not a pseudo-transaction.
Evidence: `evidence/2026-12-24-ledgerstatefix/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
