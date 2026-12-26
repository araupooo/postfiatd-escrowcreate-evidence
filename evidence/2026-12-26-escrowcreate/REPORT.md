# EscrowCreate — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation below was taken
from a local checkout of that commit with `grep -n` / direct reading; no other source was used for line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The accompanying
harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream code, and observes no ledger.
It mirrors branch order only. Section A8 separates what is source-proven, what is only modelled, and what is unproven / not
executed. Unlike a single-field transactor, this topic is branch-rich: three amount kinds (XRP, Issue, MPTIssue), two helper pairs,
and several feature/fix gates, so the 59 cases map onto real branches and their boundaries and ordering, never invented branches.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttESCROW_CREATE`, numeric type 1, handled by class `EscrowCreate`
  (`include/xrpl/protocol/detail/transactions.macro:66`). The macro comment states the type creates an escrow object
  (`include/xrpl/protocol/detail/transactions.macro:62`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable` (`include/xrpl/protocol/detail/transactions.macro:67`), gives it
  amendment `uint256{}` (`include/xrpl/protocol/detail/transactions.macro:68`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:69`).
- [FAKTA] The type-specific format requires `sfDestination` and `sfAmount` (the latter with `soeMPTSupported`), and optionally
  allows `sfCondition`, `sfCancelAfter`, `sfFinishAfter`, and `sfDestinationTag`
  (`include/xrpl/protocol/detail/transactions.macro:70-77`).
- [FAKTA] Type-specific field codes: `sfAmount` AMOUNT code 1 (`include/xrpl/protocol/detail/sfields.macro:252`), `sfDestination`
  ACCOUNT code 3 (`include/xrpl/protocol/detail/sfields.macro:326`), `sfCondition` VL code 17
  (`include/xrpl/protocol/detail/sfields.macro:306`), `sfCancelAfter` UINT32 code 36 and `sfFinishAfter` UINT32 code 37
  (`include/xrpl/protocol/detail/sfields.macro:104-105`), and `sfDestinationTag` UINT32 code 14
  (`include/xrpl/protocol/detail/sfields.macro:80`).
- [FAKTA] The common fields shared by all transaction formats are added to the type-specific fields
  (`src/libxrpl/protocol/TxFormats.cpp:58-60`): required `sfTransactionType`, `sfAccount`, `sfSequence`, `sfFee`, and
  `sfSigningPubKey`, and optional `sfFlags`, `sfSourceTag`, `sfPreviousTxnID`, `sfLastLedgerSequence`, `sfAccountTxnID`,
  `sfOperationLimit`, `sfMemos`, `sfTicketSequence`, `sfTxnSignature`, `sfSigners`, `sfNetworkID`, and `sfDelegate`
  (`src/libxrpl/protocol/TxFormats.cpp:32-50`).
- [ANALISIS] There is no owner, sequence-of-escrow, or fulfillment field in the format: the created entry is identified by the
  sender account and this transaction's own sequence value (A5), and release conditions are expressed only through the optional
  condition blob and the two optional times.
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a missing
  required field, including `sfDestination` or `sfAmount`, is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] There is no type-level feature gate. The amendment slot is `uint256{}`
  (`include/xrpl/protocol/detail/transactions.macro:68`); the feature map is built from that slot
  (`src/libxrpl/protocol/Permissions.cpp:33-36`), and `getTxFeature` returns no feature when the stored value is `uint256{}`
  (`src/libxrpl/protocol/Permissions.cpp:158-160`). Generic preflight returns `temDISABLED` only when a feature exists and is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), so that return cannot fire at the type level for this type.
- [ANALISIS] Feature sensitivity instead lives inside the branches: non-XRP amounts, MPT amounts, condition types, and the
  destination disallow flag are each gated separately (A2, A3, A5), so `temDISABLED` and `temBAD_AMOUNT` can still fire for
  particular inputs even though the type itself is never disabled.
- [FAKTA] The amendments and fixes referenced in this transactor's own code paths are `fix1543` in the flag mask
  (`src/xrpld/app/tx/detail/Escrow.cpp:122-126`), `featureTokenEscrow` and `featureMPTokensV1` and `fix1571` and
  `featureCryptoConditionsSuite` in preflight (`src/xrpld/app/tx/detail/Escrow.cpp:134`, `src/xrpld/app/tx/detail/Escrow.cpp:110`,
  `src/xrpld/app/tx/detail/Escrow.cpp:161`, `src/xrpld/app/tx/detail/Escrow.cpp:188-190`), `featureTokenEscrow` again in preclaim
  (`src/xrpld/app/tx/detail/Escrow.cpp:383`), and `fix1571`, `featureDepositAuth`, `fixIncludeKeyletFields`, and
  `featureTokenEscrow` in doApply (`src/xrpld/app/tx/detail/Escrow.cpp:461`, `src/xrpld/app/tx/detail/Escrow.cpp:524`,
  `src/xrpld/app/tx/detail/Escrow.cpp:542`, `src/xrpld/app/tx/detail/Escrow.cpp:547`). `featureTokenEscrow` and
  `featureMPTokensV1` are declared features (`include/xrpl/protocol/detail/features.macro:47`,
  `include/xrpl/protocol/detail/features.macro:64`), as are `featureDepositAuth`
  (`include/xrpl/protocol/detail/features.macro:124`) and `featureCryptoConditionsSuite`
  (`include/xrpl/protocol/detail/features.macro:142`); `fixIncludeKeyletFields` is a declared fix
  (`include/xrpl/protocol/detail/features.macro:38`).
- [FAKTA] `EscrowCreate` declares no `checkExtraFeatures` override: its header declares only the constructor,
  `makeTxConsequences`, `getFlagsMask`, `preflight`, `preclaim`, and `doApply`
  (`src/xrpld/app/tx/detail/Escrow.h:27-50`), while the sibling `EscrowFinish` in the same header does declare one
  (`src/xrpld/app/tx/detail/Escrow.h:63-64`). The base implementation returning `true` therefore applies
  (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second type-level gate. Generic preflight order is feature,
  extra features, `preflight1` (with the flag mask), the transactor's own `preflight`, `preflight2`, then
  `preflightSigValidated` (`src/xrpld/app/tx/detail/Transactor.h:416-434`).
- [FAKTA] The transactor does override `getFlagsMask`: it returns `tfUniversalMask` when `fix1543` is enabled and 0 otherwise,
  with the comment that 0 means "Allow any flags" (`src/xrpld/app/tx/detail/Escrow.cpp:122-126`), declared at
  `src/xrpld/app/tx/detail/Escrow.h:39-40`. `tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is
  `~tfUniversal` (`include/xrpl/protocol/TxFlags.h:60-63`).
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so under `fix1543` the mask evaluates to `0x3FFFFFFF` and flags
  `0x00000001` and `0xFFFFFFFF` intersect it, while `0x00000000`, `0x80000000`, `0x40000000`, and `0xC0000000` do not. Before
  `fix1543` the mask is 0, so no flag value intersects it.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`). Separately, `preflight1` returns `temINVALID_FLAG` when `tfInnerBatchTxn` is
  set but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`), and returns `temMALFORMED` when
  `sfTicketSequence` is present but `featureTicketBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:168-172`).
- [ANALISIS] The inner-batch check therefore still fires before `fix1543`, because it is not part of the mask; the harness models
  it under both mask states and does not model the ticket-field check (A8).
- [FAKTA] The class uses the `Custom` consequences factory (`src/xrpld/app/tx/detail/Escrow.h:30`) and derives directly from
  `Transactor` (`src/xrpld/app/tx/detail/Escrow.h:27`). Its `makeTxConsequences` charges the amount as potential spend only when
  the amount is XRP, and zero otherwise (`src/xrpld/app/tx/detail/Escrow.cpp:81-86`).
- [FAKTA] `noPriv` is privilege value `0x0000`, meaning the transaction can perform none of the enumerated privileged operations
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:68-70`). Delegation is permitted for this type
  (`include/xrpl/protocol/detail/transactions.macro:67`), and the generic delegation check allows delegation for a type with no
  required amendment regardless of the delegate fix state (`src/libxrpl/protocol/Permissions.cpp:182-188`); the harness does not
  model delegation execution (A8).
- [FAKTA] The ledger entry it creates is `ltESCROW`, code `0x0075` (`include/xrpl/protocol/detail/ledger_entries.macro:347`),
  with required `sfAccount`, `sfDestination`, `sfAmount`, `sfOwnerNode`, `sfPreviousTxnID`, and `sfPreviousTxnLgrSeq`, and
  optional `sfSequence`, `sfCondition`, `sfCancelAfter`, `sfFinishAfter`, `sfSourceTag`, `sfDestinationTag`,
  `sfDestinationNode`, `sfTransferRate`, and `sfIssuerNode` (`include/xrpl/protocol/detail/ledger_entries.macro:348-362`).
- [FAKTA] Entry-only field codes include `sfOwnerNode` UINT64 code 4 (`include/xrpl/protocol/detail/sfields.macro:142`),
  `sfDestinationNode` UINT64 code 9 (`include/xrpl/protocol/detail/sfields.macro:147`), `sfIssuerNode` UINT64 code 27
  (`include/xrpl/protocol/detail/sfields.macro:165`), `sfTransferRate` UINT32 code 11
  (`include/xrpl/protocol/detail/sfields.macro:77`), `sfOwnerCount` UINT32 code 13
  (`include/xrpl/protocol/detail/sfields.macro:79`), and `sfSourceTag` UINT32 code 3
  (`include/xrpl/protocol/detail/sfields.macro:69`).
- [FAKTA] The entry key is `keylet::escrow(src, seq)`, hashing the source account and sequence under the ESCROW namespace into an
  `ltESCROW` key (`src/libxrpl/protocol/Indexes.cpp:397-400`). Identity is therefore the pair (sender, sequence value); the
  destination is a stored field, not part of the key.

## A2. Preflight (own): amount kind, expiration pair, condition

- [FAKTA] `EscrowCreate::preflight` first branches on whether `sfAmount` is XRP (`src/xrpld/app/tx/detail/Escrow.cpp:131-132`).
  For a non-XRP amount, `featureTokenEscrow` being disabled returns `temBAD_AMOUNT` before any helper runs
  (`src/xrpld/app/tx/detail/Escrow.cpp:134-135`); otherwise the amount's issue type dispatches to a templated helper and a
  non-success helper result is returned directly (`src/xrpld/app/tx/detail/Escrow.cpp:137-143`). For an XRP amount, a value less
  than or equal to zero returns `temBAD_AMOUNT` (`src/xrpld/app/tx/detail/Escrow.cpp:145-149`).
- [FAKTA] The Issue helper returns `temBAD_AMOUNT` for a native or non-positive amount, then `temBAD_CURRENCY` when the currency
  is `badCurrency()`, else success (`src/xrpld/app/tx/detail/Escrow.cpp:94-104`). The amount check therefore precedes the
  currency check.
- [FAKTA] The MPTIssue helper first returns `temDISABLED` when `featureMPTokensV1` is disabled, then `temBAD_AMOUNT` for a native
  amount, an amount above `maxMPTokenAmount`, or a non-positive amount, else success
  (`src/xrpld/app/tx/detail/Escrow.cpp:108-119`).
- [ANALISIS] The same disabled-feature situation thus yields different codes by amount kind: a token amount of either kind without
  `featureTokenEscrow` is `temBAD_AMOUNT`, while an MPT amount with token escrow enabled but `featureMPTokensV1` disabled is
  `temDISABLED`. The harness keeps the two gates distinct.
- [FAKTA] Next, at least one of `sfCancelAfter` and `sfFinishAfter` must be present, else `temBAD_EXPIRATION`
  (`src/xrpld/app/tx/detail/Escrow.cpp:151-153`). If both are present, the cancel time must be strictly after the finish time:
  `sfCancelAfter <= sfFinishAfter` returns `temBAD_EXPIRATION` (`src/xrpld/app/tx/detail/Escrow.cpp:155-159`).
- [ESTIMASI] With finish time 2000, cancel times 1999 and 2000 are rejected and 2001 passes this check; either time alone passes
  it, subject to the `fix1571` rule next.
- [FAKTA] Under `fix1571`, an escrow with no `sfFinishAfter` and no `sfCondition` returns `temMALFORMED`, with the comment that
  such an escrow could otherwise be finished immediately (`src/xrpld/app/tx/detail/Escrow.cpp:161-169`). A condition alone, or a
  finish time alone, satisfies the rule; before `fix1571` a cancel-only escrow with neither passes preflight.
- [FAKTA] Last, if `sfCondition` is present it is deserialized; failure returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/Escrow.cpp:171-184`). A condition whose type is not preimage-SHA256 returns `temDISABLED` unless
  `featureCryptoConditionsSuite` is enabled (`src/xrpld/app/tx/detail/Escrow.cpp:186-190`). Otherwise preflight returns
  `tesSUCCESS` (`src/xrpld/app/tx/detail/Escrow.cpp:193`).
- [ANALISIS] Own preflight reads no ledger state: every check above is over the transaction fields and the rules
  (`src/xrpld/app/tx/detail/Escrow.cpp:129-194`). Whether the destination exists, whether the sender can fund the escrow, and
  whether the times are in the future are all later-stage questions (A3, A4). Ordering around own preflight is generic: an
  invalid flag is reported before any amount error, because `preflight1` runs before the transactor's own `preflight`
  (`src/xrpld/app/tx/detail/Transactor.h:425-429`), and any preflight error precedes preclaim
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).

## A3. Preclaim: destination, pseudo-account, token helpers

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence-proxy, prior-transaction/last-ledger, and
  signature checks, then fee and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every escrow-specific outcome below; the harness models that ordering
  with a passthrough but does not reimplement those generic checks.
- [FAKTA] Step 1: the destination account entry is read; if absent, the result is `tecNO_DST`
  (`src/xrpld/app/tx/detail/Escrow.cpp:370-372`). Step 2: if the destination is a pseudo-account, the result is
  `tecNO_PERMISSION`, with a comment stating this check is deliberately not amendment-gated
  (`src/xrpld/app/tx/detail/Escrow.cpp:374-379`). Both precede the amount-kind branch.
- [FAKTA] Step 3: only for a non-XRP amount, `featureTokenEscrow` being disabled returns `temDISABLED`, a line the source marks
  `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/Escrow.cpp:381-384`); otherwise the issue-type helper runs and its non-success result
  is returned directly (`src/xrpld/app/tx/detail/Escrow.cpp:386-393`). An XRP amount with an existing, non-pseudo destination
  returns `tesSUCCESS` with no funds check at this stage (`src/xrpld/app/tx/detail/Escrow.cpp:395`).
- [FAKTA] The Issue preclaim helper checks, in order: issuer equal to the account returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/Escrow.cpp:212-215`); absent issuer account returns `tecNO_ISSUER`
  (`src/xrpld/app/tx/detail/Escrow.cpp:218-220`); issuer without `lsfAllowTrustLineLocking` returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/Escrow.cpp:221-222`); no trust line from account to issuer in the amount's currency returns
  `tecNO_LINE` (`src/xrpld/app/tx/detail/Escrow.cpp:225-228`); a balance-sign/address-order mismatch returns `tecNO_PERMISSION`,
  both lines marked `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/Escrow.cpp:230-238`); `requireAuth` failure for the account, then
  for the destination, propagates (`src/xrpld/app/tx/detail/Escrow.cpp:240-248`); the issuer having frozen the account, then the
  destination, returns `tecFROZEN` (`src/xrpld/app/tx/detail/Escrow.cpp:250-256`); spendable balance at or below zero, or below
  the amount, returns `tecINSUFFICIENT_FUNDS` (`src/xrpld/app/tx/detail/Escrow.cpp:258-273`); and an amount that is not addable
  to the spendable balance returns `tecPRECISION_LOSS` (`src/xrpld/app/tx/detail/Escrow.cpp:275-277`), else success
  (`src/xrpld/app/tx/detail/Escrow.cpp:279`).
- [FAKTA] The MPTIssue preclaim helper checks, in order: issuer equal to the account returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/Escrow.cpp:290-293`); absent issuance returns `tecOBJECT_NOT_FOUND`
  (`src/xrpld/app/tx/detail/Escrow.cpp:295-300`); issuance without `lsfMPTCanEscrow` returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/Escrow.cpp:302-304`); issuance issuer mismatch returns `tecNO_PERMISSION`, marked `LCOV_EXCL_LINE`
  (`src/xrpld/app/tx/detail/Escrow.cpp:306-309`); the account holding no MPToken for the issuance returns `tecOBJECT_NOT_FOUND`
  (`src/xrpld/app/tx/detail/Escrow.cpp:311-313`); weak-auth `requireAuth` failure for the account, then the destination,
  propagates (`src/xrpld/app/tx/detail/Escrow.cpp:315-328`); the issuer having frozen the account, then the destination, returns
  `tecLOCKED` (`src/xrpld/app/tx/detail/Escrow.cpp:330-336`); `canTransfer` failure propagates
  (`src/xrpld/app/tx/detail/Escrow.cpp:338-341`); and spendable balance at or below zero, or below the amount, returns
  `tecINSUFFICIENT_FUNDS` (`src/xrpld/app/tx/detail/Escrow.cpp:343-358`), else success
  (`src/xrpld/app/tx/detail/Escrow.cpp:360`). There is no precision-loss check in the MPT helper.
- [ANALISIS] The two helpers are parallel but not identical: frozen means `tecFROZEN` for Issue and `tecLOCKED` for MPT, only the
  Issue helper has the trust-line, locking-flag, balance-sign, and precision checks, and only the MPT helper has the issuance,
  can-escrow-flag, MPToken-existence, and transfer checks. The harness models each helper's own order and codes.
- [ESTIMASI] Spendable-boundary examples under the modelled rule, for amount 100: spendable 0, negative, and 99 give
  `tecINSUFFICIENT_FUNDS` in both helpers, and spendable exactly 100 passes the funds check in both.
- [ANALISIS] Negative space at this stage: preclaim never checks the sender's XRP balance, the reserve, the destination tag
  requirement, or whether the times have passed; all four are doApply checks (A4), so passing preclaim does not imply the escrow
  will be created.

## A4. Apply: time, reserve, funds, destination

- [FAKTA] `doApply` first compares each present time against the parent ledger close time. Under `fix1571`, a present
  `sfCancelAfter` with `after(closeTime, cancelAfter)` returns `tecNO_PERMISSION`, then likewise for `sfFinishAfter`
  (`src/xrpld/app/tx/detail/Escrow.cpp:454-468`), where `after(now, mark)` is strictly `now > mark`
  (`src/libxrpl/ledger/View.cpp:3955-3959`). Before `fix1571`, the retained replay code returns `tecNO_PERMISSION` when the close
  time is greater than or equal to the cancel time, then likewise for the finish time, inside an `LCOV_EXCL` block
  (`src/xrpld/app/tx/detail/Escrow.cpp:469-490`).
- [ANALISIS] The equality boundary therefore flips with the fix: a time exactly equal to the parent close time passes the
  `fix1571` comparison and fails the pre-fix comparison, as the two comparisons are written. The harness models the code as
  written, not the surrounding comment's summary.
- [FAKTA] It then peeks the sender account entry; if absent it returns `tefINTERNAL`, marked `LCOV_EXCL_LINE`
  (`src/xrpld/app/tx/detail/Escrow.cpp:492-494`). The time checks precede this peek.
- [FAKTA] The reserve is computed for one more owned object than the sender currently owns:
  `accountReserve(sfOwnerCount + 1)` (`src/xrpld/app/tx/detail/Escrow.cpp:497-500`). A source balance below that reserve returns
  `tecINSUFFICIENT_RESERVE` (`src/xrpld/app/tx/detail/Escrow.cpp:502-503`). Only for an XRP amount, a source balance below
  reserve plus the amount returns `tecUNFUNDED` (`src/xrpld/app/tx/detail/Escrow.cpp:505-510`).
- [ESTIMASI] With reserve 2000 and XRP amount 100: balance 1999 gives `tecINSUFFICIENT_RESERVE`, balance 2000 through 2099 gives
  `tecUNFUNDED`, and balance exactly 2100 passes both checks. For a token amount, balance exactly 2000 passes this stage because
  there is no reserve-plus-amount check.
- [ANALISIS] The reserve is therefore charged against the sender for the new entry regardless of amount kind, while the amount
  itself is only pre-checked against the XRP balance; token funding was already checked in preclaim (A3).
- [FAKTA] The destination is then re-read: absent returns `tecNO_DST`, marked `LCOV_EXCL_LINE`
  (`src/xrpld/app/tx/detail/Escrow.cpp:513-517`); a destination with `lsfRequireDestTag` and no `sfDestinationTag` returns
  `tecDST_TAG_NEEDED` (`src/xrpld/app/tx/detail/Escrow.cpp:518-520`); and a destination with `lsfDisallowXRP` returns
  `tecNO_TARGET` only when `featureDepositAuth` is disabled, with a comment calling the disallow behaviour a bug piggybacked on
  that feature (`src/xrpld/app/tx/detail/Escrow.cpp:522-526`).
- [ANALISIS] The disallow check as written does not test whether the amount is XRP: under the pre-`featureDepositAuth` rules it
  fires for a token escrow to a disallow-flagged destination as well. The harness models the gate exactly as written and does not
  add an amount-kind condition the source does not have.
- [FAKTA] The upstream test suite exercises several of these outcomes directly, including `temBAD_EXPIRATION` on creation
  (`src/test/app/Escrow_test.cpp:426`), `tecDST_TAG_NEEDED` (`src/test/app/Escrow_test.cpp:459`), `tecUNFUNDED`
  (`src/test/app/Escrow_test.cpp:475`), `tecINSUFFICIENT_RESERVE` (`src/test/app/Escrow_test.cpp:485`), and `tecNO_TARGET`
  (`src/test/app/Escrow_test.cpp:497`).

## A5. Apply: entry creation, directories, deduction, owner count

- [FAKTA] The entry key is `keylet::escrow(account_, ctx_.tx.getSeqValue())`, using the sequence-or-ticket value, and a new entry
  is built with `sfAmount`, `sfAccount`, optional `sfCondition`, optional `sfSourceTag` copied from the transaction, and
  `sfDestination`, optional `sfCancelAfter`, optional `sfFinishAfter`, and optional `sfDestinationTag`
  (`src/xrpld/app/tx/detail/Escrow.cpp:529-540`).
- [FAKTA] Under `fixIncludeKeyletFields`, `sfSequence` is set to the same sequence value
  (`src/xrpld/app/tx/detail/Escrow.cpp:542-545`); before that fix the optional entry field is left unset. Under
  `featureTokenEscrow` with a non-XRP amount, a non-parity transfer rate is stored in `sfTransferRate`, and a parity rate stores
  nothing (`src/xrpld/app/tx/detail/Escrow.cpp:547-552`). The entry is then inserted (`src/xrpld/app/tx/detail/Escrow.cpp:554`).
- [FAKTA] Directory inserts follow in order: the sender's owner directory, failure returning `tecDIR_FULL` marked
  `LCOV_EXCL_LINE`, with the page stored in `sfOwnerNode` (`src/xrpld/app/tx/detail/Escrow.cpp:556-565`); then, only if the
  destination differs from the sender, the destination's owner directory, failure returning `tecDIR_FULL`, page stored in
  `sfDestinationNode` (`src/xrpld/app/tx/detail/Escrow.cpp:567-576`); then, only for a non-MPT token amount whose issuer differs
  from both sender and destination, the issuer's owner directory, failure returning `tecDIR_FULL`, page stored in `sfIssuerNode`,
  with a comment that MPT locked balance is tracked in the issuance object instead
  (`src/xrpld/app/tx/detail/Escrow.cpp:578-590`).
- [ANALISIS] A self-send therefore creates an entry with no `sfDestinationNode`, an XRP escrow never has an `sfIssuerNode`, and an
  MPT escrow never has one either; only an Issue escrow with a third-party issuer gets all three directory references. Insertion
  into the ledger precedes every directory insert, so each `tecDIR_FULL` return happens after the entry insert in program order;
  whether partial effects persist is a property of the surrounding apply machinery, which this pack does not model (A8).
- [FAKTA] Funding is last before the count: for XRP, the amount is subtracted from the sender's `sfBalance`
  (`src/xrpld/app/tx/detail/Escrow.cpp:592-594`); for a token amount, the issue-type lock helper runs and its non-success result
  is returned, marked `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/Escrow.cpp:595-607`). The Issue lock helper defensively returns
  `tecINTERNAL` if issuer equals sender, else propagates a `rippleCredit` failure
  (`src/xrpld/app/tx/detail/Escrow.cpp:407-430`); the MPT lock helper likewise returns `tecINTERNAL` if issuer equals sender,
  else propagates a `rippleLockEscrowMPT` failure (`src/xrpld/app/tx/detail/Escrow.cpp:432-449`), both failure returns marked
  `LCOV_EXCL_LINE`.
- [FAKTA] Finally the sender's owner count is adjusted by +1, the account entry is updated, and `tesSUCCESS` is returned
  (`src/xrpld/app/tx/detail/Escrow.cpp:609-612`). The count helper confines the adjusted count, records the change, writes
  `sfOwnerCount`, and updates the entry (`src/libxrpl/ledger/View.cpp:1110-1126`).
- [ESTIMASI] Owner-count examples under the modelled rule: a count of 0 becomes 1 and a count of 7 becomes 8, exactly +1 per
  created escrow independent of amount kind, destination, or directory count; no failure path in A4 or A5 increments it, because
  the increment is the last step.
- [ANALISIS] Negative space in doApply: it never credits the destination, never creates the destination account, never deletes or
  modifies any existing escrow, and never checks a fulfillment; the value moves only out of the sender (balance deduction or token
  lock) into the new entry's stored amount.

## A6. Ordering composition, result codes, negative-case map

- [ANALISIS] The complete modelled order is: format construction; the absent type gate and base extra-feature check; flag mask
  (fix1543-dependent) and inner-batch check; own preflight amount kind, expiration pair, fix1571 finish/condition rule, condition
  deserialize and type; generic preclaim passthrough; own preclaim destination, pseudo-account, token helper; doApply times,
  sender peek, reserve, XRP funds, destination tag/disallow; entry insert, owner directory, destination directory, issuer
  directory, deduction or lock, owner count, account update. Each stage's failure masks every later stage.
- [ANALISIS] Several codes are shared across stages and kinds: `temBAD_AMOUNT` covers a non-positive XRP amount, a token amount
  without `featureTokenEscrow`, and helper amount failures; `temDISABLED` covers the MPT feature gate, the condition-suite gate,
  and the preclaim token gate; `tecNO_PERMISSION` covers pseudo destination, issuer-equals-account, missing locking or
  can-escrow flags, balance-sign mismatch, and past times in doApply; `tecNO_DST` is checked in both preclaim and doApply. The
  stage and inputs, not the code alone, identify which check fired.
- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`). `temMALFORMED` is -299
  (`include/xrpl/protocol/TER.h:87`), followed in declaration order by `temBAD_AMOUNT`
  (`include/xrpl/protocol/TER.h:89`), `temBAD_CURRENCY` (`include/xrpl/protocol/TER.h:90`), and `temBAD_EXPIRATION`
  (`include/xrpl/protocol/TER.h:91`), with `temINVALID_FLAG` (`include/xrpl/protocol/TER.h:111`) and `temDISABLED`
  (`include/xrpl/protocol/TER.h:114`) later in the same enumeration.
- [ESTIMASI] Counting from `temMALFORMED` at -299 in declaration order gives `temBAD_AMOUNT` -298, `temBAD_CURRENCY` -297,
  `temBAD_EXPIRATION` -296, `temINVALID_FLAG` -276, and `temDISABLED` -273; these are arithmetic on the cited declarations, not
  separately read constants.
- [FAKTA] `tefFAILURE` is -199 (`include/xrpl/protocol/TER.h:166`), with `tefINTERNAL` following in declaration order
  (`include/xrpl/protocol/TER.h:173`).
- [ESTIMASI] The same counting gives `tefINTERNAL` -192.
- [FAKTA] The tec codes used here carry explicit values: `tecDIR_FULL` 121 (`include/xrpl/protocol/TER.h:287`), `tecNO_DST` 124
  (`include/xrpl/protocol/TER.h:290`), `tecUNFUNDED` 129 (`include/xrpl/protocol/TER.h:295`), `tecNO_ISSUER` 133
  (`include/xrpl/protocol/TER.h:299`), `tecNO_AUTH` 134 (`include/xrpl/protocol/TER.h:300`), `tecNO_LINE` 135
  (`include/xrpl/protocol/TER.h:301`), `tecFROZEN` 137 (`include/xrpl/protocol/TER.h:303`), `tecNO_TARGET` 138
  (`include/xrpl/protocol/TER.h:304`), `tecNO_PERMISSION` 139 (`include/xrpl/protocol/TER.h:305`),
  `tecINSUFFICIENT_RESERVE` 141 (`include/xrpl/protocol/TER.h:307`), `tecDST_TAG_NEEDED` 143
  (`include/xrpl/protocol/TER.h:309`), `tecINTERNAL` 144 (`include/xrpl/protocol/TER.h:310`), `tecINSUFFICIENT_FUNDS` 159
  (`include/xrpl/protocol/TER.h:325`), `tecOBJECT_NOT_FOUND` 160 (`include/xrpl/protocol/TER.h:326`), `tecLOCKED` 192
  (`include/xrpl/protocol/TER.h:358`), and `tecPRECISION_LOSS` 197 (`include/xrpl/protocol/TER.h:363`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field (construction rejection,
  no TER); non-universal flag bit under `fix1543`, or inner-batch bit without `featureBatch` (`temINVALID_FLAG`); token amount
  without `featureTokenEscrow`, non-positive or native amount, MPT amount above the maximum (`temBAD_AMOUNT`); MPT amount without
  `featureMPTokensV1` (`temDISABLED`); bad Issue currency (`temBAD_CURRENCY`); no time field, or cancel not strictly after finish
  (`temBAD_EXPIRATION`); cancel-only without condition under `fix1571`, or malformed condition (`temMALFORMED`); non-preimage
  condition without the suite (`temDISABLED`); generic preclaim failure (passthrough); absent destination (`tecNO_DST`); pseudo
  destination (`tecNO_PERMISSION`); token amount reaching preclaim without `featureTokenEscrow` (`temDISABLED`); then the Issue
  helper's `tecNO_PERMISSION` / `tecNO_ISSUER` / `tecNO_LINE` / propagated auth / `tecFROZEN` / `tecINSUFFICIENT_FUNDS` /
  `tecPRECISION_LOSS`, or the MPT helper's `tecNO_PERMISSION` / `tecOBJECT_NOT_FOUND` / propagated auth / `tecLOCKED` /
  propagated transfer / `tecINSUFFICIENT_FUNDS`; past cancel or finish time (`tecNO_PERMISSION`); absent sender entry
  (`tefINTERNAL`); balance below reserve (`tecINSUFFICIENT_RESERVE`); XRP balance below reserve plus amount (`tecUNFUNDED`);
  absent destination again (`tecNO_DST`); required destination tag missing (`tecDST_TAG_NEEDED`); disallow-flagged destination
  before `featureDepositAuth` (`tecNO_TARGET`); directory insert failure (`tecDIR_FULL`); issuer-equals-sender in the lock helper
  (`tecINTERNAL`) or a propagated lock failure. No type-level `temDISABLED` case exists, and no fulfillment, wrong-owner, or
  already-exists case exists anywhere in the creation path.
- [ANALISIS] The code families track the stage: caller-input problems in preflight are tem codes, ledger-state problems from
  preclaim onward are tec codes (the preclaim token gate's `temDISABLED` being the exception, on an `LCOV_EXCL_LINE`), and the
  single tef code indicates ledger-state inconsistency rather than a malformed request.

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, the absent type gate, the absent `checkExtraFeatures` override, the fix1543-dependent flag
  mask, branch order in preflight, preclaim, both helper pairs, and doApply, result codes, entry format and key, directory-insert
  order and conditions, and the single owner-count increment, as cited above, at the single pinned commit named at the top.
  Behaviour at any other commit is out of scope.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs. It does not execute
  postfiatd, does not serialize transactions, and observes no ledger, so it cannot evidence consensus, fee, signature,
  sequence-proxy, ticket, delegation, or reserve-schedule behaviour beyond the rules stated in the source; the reserve amount,
  spendable balances, condition type, and directory outcomes are supplied as inputs, not computed. The numeric tem/tef values
  counted from declaration order and all numeric examples are modelled interpretations of the cited code, checked for internal
  consistency by the harness cases, not measured on a ledger. Helper internals behind `requireAuth`, `isFrozen`, `accountHolds`,
  `canAdd`, `canTransfer`, `rippleCredit`, `rippleLockEscrowMPT`, `transferRate`, and condition deserialization are modelled by
  their return values only.
- Unproven / not executed: paths the source marks `LCOV_EXCL_LINE` or `LCOV_EXCL` (the preclaim token gate, the balance-sign and
  issuance-issuer mismatch returns, the pre-fix1571 time comparison, the doApply `tefINTERNAL`, `tecNO_DST`, and `tecDIR_FULL`
  returns, and the lock-helper failure returns) are modelled from the code text; no claim is made that upstream tests reach them.
  Partial-effect persistence after a failing directory insert or lock, directory-page behaviour, owner-count confinement at its
  limits, invariant enforcement, metadata contents, and the sibling `EscrowFinish`/`EscrowCancel` paths are not analysed. The
  missing-required-field path produces no TER in the source; its harness label is a modelling label, flagged wherever it appears.
