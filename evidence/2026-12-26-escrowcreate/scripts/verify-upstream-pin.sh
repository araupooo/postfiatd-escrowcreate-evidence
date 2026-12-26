#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "EscrowCreate::getFlagsMask" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "EscrowCreate::preflight" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "EscrowCreate::preclaim" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "EscrowCreate::doApply" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "escrowCreatePreflightHelper" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "escrowCreatePreclaimHelper" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "escrowLockApplyHelper" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "temBAD_EXPIRATION" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "tecINSUFFICIENT_RESERVE" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "tecDIR_FULL" src/xrpld/app/tx/detail/Escrow.cpp
grep -n "ttESCROW_CREATE, 1" include/xrpl/protocol/detail/transactions.macro
grep -n "sfDestination, soeREQUIRED" include/xrpl/protocol/detail/transactions.macro
grep -n "sfAmount, soeREQUIRED, soeMPTSupported" include/xrpl/protocol/detail/transactions.macro
grep -n "class EscrowCreate : public Transactor" src/xrpld/app/tx/detail/Escrow.h
grep -n "ltESCROW, 0x0075" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "sfCancelAfter,              UINT32,    36" include/xrpl/protocol/detail/sfields.macro
grep -n "indexHash(LedgerNameSpace::ESCROW" src/libxrpl/protocol/Indexes.cpp
grep -n "getTxFeature" src/libxrpl/protocol/Permissions.cpp

echo "UPSTREAM PIN CHECK PASS"
