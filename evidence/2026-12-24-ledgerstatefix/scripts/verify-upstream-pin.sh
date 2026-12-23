#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "ttLEDGER_STATE_FIX" include/xrpl/protocol/detail/transactions.macro
grep -n "nfTokenPageLink = 1" src/xrpld/app/tx/detail/LedgerStateFix.h
grep -n "LedgerStateFix::preflight" src/xrpld/app/tx/detail/LedgerStateFix.cpp
grep -n "repairNFTokenDirectoryLinks" src/xrpld/app/tx/detail/NFTokenUtils.cpp
grep -n "fixNFTokenPageLinks" include/xrpl/protocol/detail/features.macro
grep -n "tefINVALID_LEDGER_FIX_TYPE" include/xrpl/protocol/TER.h
grep -n "ltNFTOKEN_PAGE" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "nftpage_max" src/libxrpl/protocol/Indexes.cpp
echo "UPSTREAM PIN CHECK PASS"
