#!/usr/bin/env python3
"""Synthetic branch model of EscrowCreate at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
the absent type-level feature gate, the fix1543-dependent flag mask, own
preflight (amount kind, expiration pair, fix1571 finish/condition rule,
condition type), preclaim (destination, pseudo-account, token helpers for
Issue and MPTIssue amounts), and doApply (time checks, reserve and funds,
destination tag / disallow checks, entry creation, directory inserts,
balance deduction or token lock, owner count). Result strings are the TER
names used by that source; one label ("format_rejected") is a modelling
label for a path where the source produces no TER at all, and is marked
as such in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

# (field, style): type-specific fields, then common fields.
TX_FIELDS = (
    ("sfDestination", "soeREQUIRED"),
    ("sfAmount", "soeREQUIRED"),
    ("sfCondition", "soeOPTIONAL"),
    ("sfCancelAfter", "soeOPTIONAL"),
    ("sfFinishAfter", "soeOPTIONAL"),
    ("sfDestinationTag", "soeOPTIONAL"),
    ("sfTransactionType", "soeREQUIRED"),
    ("sfFlags", "soeOPTIONAL"),
    ("sfSourceTag", "soeOPTIONAL"),
    ("sfAccount", "soeREQUIRED"),
    ("sfSequence", "soeREQUIRED"),
    ("sfPreviousTxnID", "soeOPTIONAL"),
    ("sfLastLedgerSequence", "soeOPTIONAL"),
    ("sfAccountTxnID", "soeOPTIONAL"),
    ("sfFee", "soeREQUIRED"),
    ("sfOperationLimit", "soeOPTIONAL"),
    ("sfMemos", "soeOPTIONAL"),
    ("sfSigningPubKey", "soeREQUIRED"),
    ("sfTicketSequence", "soeOPTIONAL"),
    ("sfTxnSignature", "soeOPTIONAL"),
    ("sfSigners", "soeOPTIONAL"),
    ("sfNetworkID", "soeOPTIONAL"),
    ("sfDelegate", "soeOPTIONAL"),
)

ALL_REQUIRED = frozenset(
    name for name, style in TX_FIELDS if style == "soeREQUIRED")


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(amendment=None, enabled=False):
    """invokePreflight feature gate. This type's amendment slot is
    uint256{}, which getTxFeature maps to no feature."""
    if amendment is not None and not enabled:
        return "temDISABLED"
    return "tesSUCCESS"


def check_extra_features():
    """EscrowCreate declares no checkExtraFeatures override (unlike
    EscrowFinish): the base implementation returns true."""
    return True


def flags_mask(fix1543=True):
    """EscrowCreate::getFlagsMask: fix1543 ? tfUniversalMask : 0,
    where mask 0 means allow any flags."""
    return UNIVERSAL_MASK if fix1543 else 0


def flag_check(flags, fix1543=True, feature_batch=True):
    if flags & flags_mask(fix1543):
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(kind="xrp", amount=100, native=False, bad_currency=False,
                  over_mpt_max=False, token_escrow=True, mptokens_v1=True,
                  cancel_after=None, finish_after=2000, fix1571=True,
                  condition=None, crypto_suite=False):
    """EscrowCreate::preflight in source order. kind is xrp/issue/mpt;
    condition is None/preimage/other/malformed."""
    if kind != "xrp":
        if not token_escrow:
            return "temBAD_AMOUNT"
        if kind == "issue":
            if native or amount <= 0:
                return "temBAD_AMOUNT"
            if bad_currency:
                return "temBAD_CURRENCY"
        else:  # mpt
            if not mptokens_v1:
                return "temDISABLED"
            if native or over_mpt_max or amount <= 0:
                return "temBAD_AMOUNT"
    else:
        if amount <= 0:
            return "temBAD_AMOUNT"
    if cancel_after is None and finish_after is None:
        return "temBAD_EXPIRATION"
    if (cancel_after is not None and finish_after is not None
            and cancel_after <= finish_after):
        return "temBAD_EXPIRATION"
    if fix1571 and finish_after is None and condition is None:
        return "temMALFORMED"
    if condition is not None:
        if condition == "malformed":
            return "temMALFORMED"
        if condition != "preimage" and not crypto_suite:
            return "temDISABLED"
    return "tesSUCCESS"


def preclaim(kind="xrp", dest_exists=True, dest_pseudo=False,
             token_escrow=True, issuer_is_account=False,
             issuer_exists=True, locking_flag=True, line_exists=True,
             balance_sign=0, issuer_above_account=True,
             auth_account="tesSUCCESS", auth_dest="tesSUCCESS",
             frozen_account=False, frozen_dest=False,
             spendable=1000, amount=100, can_add=True,
             issuance_exists=True, can_escrow_flag=True,
             issuance_issuer_matches=True, mptoken_exists=True,
             can_transfer="tesSUCCESS"):
    """EscrowCreate::preclaim plus its Issue/MPTIssue helpers, in
    source order. Frozen means tecFROZEN for Issue, tecLOCKED for MPT."""
    if not dest_exists:
        return "tecNO_DST"
    if dest_pseudo:
        return "tecNO_PERMISSION"
    if kind == "xrp":
        return "tesSUCCESS"
    if not token_escrow:
        return "temDISABLED"
    if kind == "issue":
        if issuer_is_account:
            return "tecNO_PERMISSION"
        if not issuer_exists:
            return "tecNO_ISSUER"
        if not locking_flag:
            return "tecNO_PERMISSION"
        if not line_exists:
            return "tecNO_LINE"
        if balance_sign > 0 and not issuer_above_account:
            return "tecNO_PERMISSION"
        if balance_sign < 0 and issuer_above_account:
            return "tecNO_PERMISSION"
        if auth_account != "tesSUCCESS":
            return auth_account
        if auth_dest != "tesSUCCESS":
            return auth_dest
        if frozen_account or frozen_dest:
            return "tecFROZEN"
        if spendable <= 0 or spendable < amount:
            return "tecINSUFFICIENT_FUNDS"
        if not can_add:
            return "tecPRECISION_LOSS"
        return "tesSUCCESS"
    # mpt
    if issuer_is_account:
        return "tecNO_PERMISSION"
    if not issuance_exists:
        return "tecOBJECT_NOT_FOUND"
    if not can_escrow_flag:
        return "tecNO_PERMISSION"
    if not issuance_issuer_matches:
        return "tecNO_PERMISSION"
    if not mptoken_exists:
        return "tecOBJECT_NOT_FOUND"
    if auth_account != "tesSUCCESS":
        return auth_account
    if auth_dest != "tesSUCCESS":
        return auth_dest
    if frozen_account or frozen_dest:
        return "tecLOCKED"
    if can_transfer != "tesSUCCESS":
        return can_transfer
    if spendable <= 0 or spendable < amount:
        return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"


def do_apply(fix1571=True, close_time=1000, cancel_after=None,
             finish_after=2000, account_exists=True, balance=10000,
             reserve=2000, kind="xrp", amount=100, dest_exists=True,
             require_dest_tag=False, dest_tag_present=False,
             deposit_auth=True, disallow_xrp=False, dest_is_self=False,
             issuer_distinct=False, owner_dir_ok=True, dest_dir_ok=True,
             issuer_dir_ok=True, lock_result="tesSUCCESS",
             issuer_is_sender=False, transfer_rate_parity=True,
             token_escrow=True, fix_include_keylet=True, owner_count=3):
    """EscrowCreate::doApply in source order. Returns (result, effects,
    owner_count). reserve is accountReserve(owner_count + 1), supplied
    by the caller as the source computes it from the fee schedule."""
    effects = []
    if fix1571:
        # after(now, mark) is now > mark, strictly.
        if cancel_after is not None and close_time > cancel_after:
            return ("tecNO_PERMISSION", tuple(effects), owner_count)
        if finish_after is not None and close_time > finish_after:
            return ("tecNO_PERMISSION", tuple(effects), owner_count)
    else:
        if cancel_after is not None and close_time >= cancel_after:
            return ("tecNO_PERMISSION", tuple(effects), owner_count)
        if finish_after is not None and close_time >= finish_after:
            return ("tecNO_PERMISSION", tuple(effects), owner_count)
    if not account_exists:
        return ("tefINTERNAL", tuple(effects), owner_count)
    if balance < reserve:
        return ("tecINSUFFICIENT_RESERVE", tuple(effects), owner_count)
    if kind == "xrp" and balance < reserve + amount:
        return ("tecUNFUNDED", tuple(effects), owner_count)
    if not dest_exists:
        return ("tecNO_DST", tuple(effects), owner_count)
    if require_dest_tag and not dest_tag_present:
        return ("tecDST_TAG_NEEDED", tuple(effects), owner_count)
    if not deposit_auth and disallow_xrp:
        return ("tecNO_TARGET", tuple(effects), owner_count)
    effects.append("insert_escrow")
    if fix_include_keylet:
        effects.append("set_sequence_field")
    if token_escrow and kind != "xrp" and not transfer_rate_parity:
        effects.append("set_transfer_rate")
    if not owner_dir_ok:
        return ("tecDIR_FULL", tuple(effects), owner_count)
    effects.append("owner_dir_insert")
    if not dest_is_self:
        if not dest_dir_ok:
            return ("tecDIR_FULL", tuple(effects), owner_count)
        effects.append("destination_dir_insert")
    if kind != "xrp" and issuer_distinct and kind != "mpt":
        if not issuer_dir_ok:
            return ("tecDIR_FULL", tuple(effects), owner_count)
        effects.append("issuer_dir_insert")
    if kind == "xrp":
        effects.append("deduct_balance")
    else:
        if issuer_is_sender:
            return ("tecINTERNAL", tuple(effects), owner_count)
        if lock_result != "tesSUCCESS":
            return (lock_result, tuple(effects), owner_count)
        effects.append("lock_token")
    owner_count += 1
    effects.append("owner_count_plus_1")
    effects.append("update_account")
    return ("tesSUCCESS", tuple(effects), owner_count)


def apply_flow(present_fields=None, flags=0, fix1543=True,
               feature_batch=True, generic_preclaim="tesSUCCESS",
               preflight_kwargs=None, preclaim_kwargs=None,
               apply_kwargs=None):
    """Full modelled order: format, gate, flags, own preflight,
    generic preclaim passthrough, own preclaim, doApply."""
    if present_fields is None:
        present_fields = ALL_REQUIRED
    if format_check(present_fields) != "format_ok":
        return ("format_rejected", ())
    result = gate()
    if result != "tesSUCCESS":
        return (result, ())
    if not check_extra_features():
        return ("temDISABLED", ())
    result = flag_check(flags, fix1543, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(**(preflight_kwargs or {}))
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    result = preclaim(**(preclaim_kwargs or {}))
    if result != "tesSUCCESS":
        return (result, ())
    result, effects, _ = do_apply(**(apply_kwargs or {}))
    return (result, effects)


def check(name, detail, condition):
    return {"case": name, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, gate, flags.
    add(check("format_required_fields_present",
              "sfDestination and sfAmount plus common required fields "
              "present: format ok",
              format_check(ALL_REQUIRED) == "format_ok"))
    add(check("format_missing_destination_or_amount_rejected",
              "sfDestination or sfAmount absent: construction rejects, "
              "no TER",
              format_check(ALL_REQUIRED - {"sfDestination"})
              == "format_rejected"
              and format_check(ALL_REQUIRED - {"sfAmount"})
              == "format_rejected"))
    add(check("format_missing_common_required_rejected",
              "sfAccount or sfFee absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfAccount"})
              == "format_rejected"
              and format_check(ALL_REQUIRED - {"sfFee"})
              == "format_rejected"))
    add(check("format_optional_fields_absent_ok",
              "condition, both times, destination tag and every common "
              "optional absent: format ok (preflight is separate)",
              format_check(ALL_REQUIRED) == "format_ok"))
    add(check("gate_no_amendment_never_disabled",
              "amendment slot uint256{} maps to no feature and no "
              "checkExtraFeatures override: no type gate fires",
              gate() == "tesSUCCESS" and gate(enabled=True)
              == "tesSUCCESS" and check_extra_features() is True))
    add(check("flags_fix1543_low_bit_invalid",
              "fix1543 on: flags=0x00000001 and 0xFFFFFFFF intersect "
              "tfUniversalMask -> temINVALID_FLAG",
              flag_check(0x00000001) == "temINVALID_FLAG"
              and flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))
    add(check("flags_fix1543_universal_bits_pass",
              "fix1543 on: 0, tfFullyCanonicalSig, and both universal "
              "bits (batch enabled) pass",
              flag_check(0) == "tesSUCCESS"
              and flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"
              and flag_check(TF_UNIVERSAL) == "tesSUCCESS"))
    add(check("flags_pre_fix1543_any_flags_allowed",
              "fix1543 off: mask is 0, so even 0xFFFFFFFF passes the "
              "mask check",
              flags_mask(fix1543=False) == 0
              and flag_check(0xFFFFFFFF, fix1543=False)
              == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> "
              "temINVALID_FLAG under either mask",
              flag_check(TF_INNER_BATCH_TXN, feature_batch=False)
              == "temINVALID_FLAG"
              and flag_check(TF_INNER_BATCH_TXN, fix1543=False,
                             feature_batch=False) == "temINVALID_FLAG"))

    # Own preflight: amount kind first.
    add(check("preflight_xrp_zero_or_negative_bad_amount",
              "XRP amount 0 or negative -> temBAD_AMOUNT",
              own_preflight(amount=0) == "temBAD_AMOUNT"
              and own_preflight(amount=-5) == "temBAD_AMOUNT"))
    add(check("preflight_xrp_positive_finish_only_passes",
              "positive XRP with only sfFinishAfter passes preflight",
              own_preflight() == "tesSUCCESS"))
    add(check("preflight_token_without_token_escrow_bad_amount",
              "non-XRP amount with featureTokenEscrow off -> "
              "temBAD_AMOUNT, before any helper check",
              own_preflight(kind="issue", token_escrow=False)
              == "temBAD_AMOUNT"
              and own_preflight(kind="mpt", token_escrow=False,
                                mptokens_v1=False) == "temBAD_AMOUNT"))
    add(check("preflight_issue_native_or_nonpositive_bad_amount",
              "Issue amount native or <= 0 -> temBAD_AMOUNT",
              own_preflight(kind="issue", native=True)
              == "temBAD_AMOUNT"
              and own_preflight(kind="issue", amount=0)
              == "temBAD_AMOUNT"))
    add(check("preflight_issue_bad_currency_after_amount",
              "positive Issue amount with badCurrency -> "
              "temBAD_CURRENCY; nonpositive masks it",
              own_preflight(kind="issue", bad_currency=True)
              == "temBAD_CURRENCY"
              and own_preflight(kind="issue", amount=0,
                                bad_currency=True) == "temBAD_AMOUNT"))
    add(check("preflight_mpt_without_mptokens_v1_disabled",
              "MPT amount with featureMPTokensV1 off -> temDISABLED",
              own_preflight(kind="mpt", mptokens_v1=False)
              == "temDISABLED"))
    add(check("preflight_mpt_native_over_max_or_nonpositive",
              "MPT amount native, above maxMPTokenAmount, or <= 0 -> "
              "temBAD_AMOUNT",
              own_preflight(kind="mpt", native=True) == "temBAD_AMOUNT"
              and own_preflight(kind="mpt", over_mpt_max=True)
              == "temBAD_AMOUNT"
              and own_preflight(kind="mpt", amount=0)
              == "temBAD_AMOUNT"
              and own_preflight(kind="mpt") == "tesSUCCESS"
              and own_preflight(kind="issue") == "tesSUCCESS"))

    # Own preflight: expiration pair, fix1571, condition.
    add(check("preflight_neither_time_bad_expiration",
              "neither sfCancelAfter nor sfFinishAfter -> "
              "temBAD_EXPIRATION",
              own_preflight(cancel_after=None, finish_after=None,
                            condition="preimage")
              == "temBAD_EXPIRATION"))
    add(check("preflight_cancel_not_after_finish_bad_expiration",
              "cancel equal to finish, or cancel before finish -> "
              "temBAD_EXPIRATION",
              own_preflight(cancel_after=2000, finish_after=2000)
              == "temBAD_EXPIRATION"
              and own_preflight(cancel_after=1999, finish_after=2000)
              == "temBAD_EXPIRATION"
              and own_preflight(cancel_after=2001, finish_after=2000)
              == "tesSUCCESS"))
    add(check("preflight_fix1571_cancel_only_no_condition_malformed",
              "fix1571 on, cancel only, no condition -> temMALFORMED",
              own_preflight(cancel_after=3000, finish_after=None)
              == "temMALFORMED"))
    add(check("preflight_fix1571_condition_satisfies_cancel_only",
              "fix1571 on, cancel only with a preimage condition "
              "passes",
              own_preflight(cancel_after=3000, finish_after=None,
                            condition="preimage") == "tesSUCCESS"))
    add(check("preflight_pre_fix1571_cancel_only_passes",
              "fix1571 off, cancel only, no condition passes "
              "preflight",
              own_preflight(cancel_after=3000, finish_after=None,
                            fix1571=False) == "tesSUCCESS"))
    add(check("preflight_condition_malformed",
              "condition bytes that do not deserialize -> "
              "temMALFORMED",
              own_preflight(condition="malformed") == "temMALFORMED"))
    add(check("preflight_condition_type_suite_gate",
              "non-preimage condition without "
              "featureCryptoConditionsSuite -> temDISABLED; with the "
              "suite, or preimage without it, passes",
              own_preflight(condition="other") == "temDISABLED"
              and own_preflight(condition="other", crypto_suite=True)
              == "tesSUCCESS"
              and own_preflight(condition="preimage") == "tesSUCCESS"))
    add(check("preflight_amount_precedes_expiration_and_condition",
              "bad amount masks missing times and a malformed "
              "condition",
              own_preflight(amount=0, cancel_after=None,
                            finish_after=None, condition="malformed")
              == "temBAD_AMOUNT"))

    # Preclaim: destination, pseudo-account, token helpers.
    add(check("preclaim_dest_absent_no_dst",
              "destination account absent -> tecNO_DST",
              preclaim(dest_exists=False) == "tecNO_DST"
              and preclaim() == "tesSUCCESS"))
    add(check("preclaim_pseudo_dest_no_permission",
              "pseudo-account destination -> tecNO_PERMISSION",
              preclaim(dest_pseudo=True) == "tecNO_PERMISSION"))
    add(check("preclaim_dest_checks_precede_token_helper",
              "absent or pseudo destination masks every token-helper "
              "failure",
              preclaim(kind="issue", dest_exists=False,
                       issuer_is_account=True) == "tecNO_DST"
              and preclaim(kind="mpt", dest_pseudo=True,
                           issuance_exists=False)
              == "tecNO_PERMISSION"))
    add(check("preclaim_token_without_token_escrow_disabled",
              "non-XRP amount reaching preclaim with "
              "featureTokenEscrow off -> temDISABLED",
              preclaim(kind="issue", token_escrow=False)
              == "temDISABLED"))
    add(check("preclaim_issue_issuer_is_account_no_permission",
              "Issue issuer equal to the account -> tecNO_PERMISSION, "
              "first helper check",
              preclaim(kind="issue", issuer_is_account=True,
                       issuer_exists=False) == "tecNO_PERMISSION"))
    add(check("preclaim_issue_issuer_absent_or_no_locking",
              "issuer account absent -> tecNO_ISSUER; issuer without "
              "lsfAllowTrustLineLocking -> tecNO_PERMISSION",
              preclaim(kind="issue", issuer_exists=False)
              == "tecNO_ISSUER"
              and preclaim(kind="issue", locking_flag=False)
              == "tecNO_PERMISSION"))
    add(check("preclaim_issue_no_trust_line",
              "no trust line to the issuer -> tecNO_LINE",
              preclaim(kind="issue", line_exists=False)
              == "tecNO_LINE"))
    add(check("preclaim_issue_balance_sign_address_rule",
              "positive balance with issuer below account, or "
              "negative with issuer above -> tecNO_PERMISSION; "
              "matching signs pass this check",
              preclaim(kind="issue", balance_sign=1,
                       issuer_above_account=False)
              == "tecNO_PERMISSION"
              and preclaim(kind="issue", balance_sign=-1,
                           issuer_above_account=True)
              == "tecNO_PERMISSION"
              and preclaim(kind="issue", balance_sign=1,
                           issuer_above_account=True) == "tesSUCCESS"))
    add(check("preclaim_issue_require_auth_passthrough_order",
              "requireAuth failure for account propagates before the "
              "destination check",
              preclaim(kind="issue", auth_account="tecNO_AUTH",
                       auth_dest="tecNO_LINE") == "tecNO_AUTH"
              and preclaim(kind="issue", auth_dest="tecNO_AUTH")
              == "tecNO_AUTH"))
    add(check("preclaim_issue_frozen_account_or_dest",
              "issuer froze the account or the destination -> "
              "tecFROZEN",
              preclaim(kind="issue", frozen_account=True)
              == "tecFROZEN"
              and preclaim(kind="issue", frozen_dest=True)
              == "tecFROZEN"))
    add(check("preclaim_issue_insufficient_funds_boundaries",
              "spendable 0, negative, or below amount -> "
              "tecINSUFFICIENT_FUNDS; exactly amount passes",
              preclaim(kind="issue", spendable=0)
              == "tecINSUFFICIENT_FUNDS"
              and preclaim(kind="issue", spendable=99)
              == "tecINSUFFICIENT_FUNDS"
              and preclaim(kind="issue", spendable=100)
              == "tesSUCCESS"))
    add(check("preclaim_issue_precision_loss_last",
              "sufficient spendable but not canAdd -> "
              "tecPRECISION_LOSS; insufficient masks it",
              preclaim(kind="issue", can_add=False)
              == "tecPRECISION_LOSS"
              and preclaim(kind="issue", spendable=1, can_add=False)
              == "tecINSUFFICIENT_FUNDS"))
    add(check("preclaim_mpt_issuance_and_flag_checks",
              "issuance absent -> tecOBJECT_NOT_FOUND; no "
              "lsfMPTCanEscrow or issuer mismatch -> "
              "tecNO_PERMISSION",
              preclaim(kind="mpt", issuance_exists=False)
              == "tecOBJECT_NOT_FOUND"
              and preclaim(kind="mpt", can_escrow_flag=False)
              == "tecNO_PERMISSION"
              and preclaim(kind="mpt", issuance_issuer_matches=False)
              == "tecNO_PERMISSION"))
    add(check("preclaim_mpt_token_auth_locked_transfer",
              "no MPToken -> tecOBJECT_NOT_FOUND; auth failure "
              "propagates; frozen -> tecLOCKED; canTransfer failure "
              "propagates",
              preclaim(kind="mpt", mptoken_exists=False)
              == "tecOBJECT_NOT_FOUND"
              and preclaim(kind="mpt", auth_dest="tecNO_AUTH")
              == "tecNO_AUTH"
              and preclaim(kind="mpt", frozen_account=True)
              == "tecLOCKED"
              and preclaim(kind="mpt", can_transfer="tecNO_AUTH")
              == "tecNO_AUTH"))
    add(check("preclaim_mpt_insufficient_and_exact_pass",
              "MPT spendable below amount -> "
              "tecINSUFFICIENT_FUNDS; exactly amount passes",
              preclaim(kind="mpt", spendable=99)
              == "tecINSUFFICIENT_FUNDS"
              and preclaim(kind="mpt", spendable=100) == "tesSUCCESS"))

    # doApply: times, reserve, funds, destination.
    add(check("apply_fix1571_past_cancel_or_finish_no_permission",
              "fix1571 on: close time strictly after cancel or "
              "finish -> tecNO_PERMISSION, cancel checked first",
              do_apply(cancel_after=999, finish_after=2000)[0]
              == "tecNO_PERMISSION"
              and do_apply(finish_after=999)[0] == "tecNO_PERMISSION"))
    add(check("apply_time_equality_fix1571_vs_pre_fix",
              "time equal to close: passes under fix1571 (after is "
              "strict), fails pre-fix (>= comparison)",
              do_apply(finish_after=1000)[0] == "tesSUCCESS"
              and do_apply(finish_after=1000, fix1571=False)[0]
              == "tecNO_PERMISSION"))
    add(check("apply_account_absent_tef_internal_after_times",
              "past time masks absent account; with future times, "
              "absent account -> tefINTERNAL",
              do_apply(finish_after=999, account_exists=False)[0]
              == "tecNO_PERMISSION"
              and do_apply(account_exists=False)[0] == "tefINTERNAL"))
    add(check("apply_insufficient_reserve_boundary",
              "balance below reserve(ownerCount+1) -> "
              "tecINSUFFICIENT_RESERVE; balance equal to reserve "
              "passes that check",
              do_apply(balance=1999)[0] == "tecINSUFFICIENT_RESERVE"
              and do_apply(balance=2000, amount=0)[0] == "tesSUCCESS"))
    add(check("apply_xrp_unfunded_boundary",
              "balance covers reserve but not reserve+amount -> "
              "tecUNFUNDED; exactly reserve+amount passes",
              do_apply(balance=2099)[0] == "tecUNFUNDED"
              and do_apply(balance=2100)[0] == "tesSUCCESS"
              and do_apply(kind="issue", balance=2000)[0]
              == "tesSUCCESS"))
    add(check("apply_dest_absent_and_tag_needed",
              "destination absent in doApply -> tecNO_DST; "
              "lsfRequireDestTag without sfDestinationTag -> "
              "tecDST_TAG_NEEDED; tag present passes",
              do_apply(dest_exists=False)[0] == "tecNO_DST"
              and do_apply(require_dest_tag=True)[0]
              == "tecDST_TAG_NEEDED"
              and do_apply(require_dest_tag=True,
                           dest_tag_present=True)[0] == "tesSUCCESS"))
    add(check("apply_disallow_xrp_deposit_auth_gate",
              "lsfDisallowXRP destination: tecNO_TARGET only when "
              "featureDepositAuth is off",
              do_apply(disallow_xrp=True, deposit_auth=False)[0]
              == "tecNO_TARGET"
              and do_apply(disallow_xrp=True, deposit_auth=True)[0]
              == "tesSUCCESS"))

    # doApply: creation effects and directory inserts.
    add(check("apply_xrp_success_effects_order",
              "XRP success: insert, sequence field, owner dir, "
              "destination dir, deduct, owner count +1, update",
              do_apply() == ("tesSUCCESS",
                             ("insert_escrow", "set_sequence_field",
                              "owner_dir_insert",
                              "destination_dir_insert",
                              "deduct_balance", "owner_count_plus_1",
                              "update_account"), 4)))
    add(check("apply_self_send_no_destination_node",
              "destination equal to account: no destination "
              "directory insert",
              "destination_dir_insert" not in
              do_apply(dest_is_self=True)[1]
              and do_apply(dest_is_self=True)[0] == "tesSUCCESS"))
    add(check("apply_token_issuer_dir_and_transfer_rate",
              "Issue escrow with distinct issuer and non-parity rate: "
              "transfer rate set, issuer directory inserted, token "
              "locked instead of XRP deducted",
              do_apply(kind="issue", issuer_distinct=True,
                       transfer_rate_parity=False)[1]
              == ("insert_escrow", "set_sequence_field",
                  "set_transfer_rate", "owner_dir_insert",
                  "destination_dir_insert", "issuer_dir_insert",
                  "lock_token", "owner_count_plus_1",
                  "update_account")))
    add(check("apply_mpt_no_issuer_dir_no_parity_rate_field",
              "MPT escrow: no issuer directory insert; parity rate "
              "sets no sfTransferRate",
              "issuer_dir_insert" not in
              do_apply(kind="mpt", issuer_distinct=True)[1]
              and "set_transfer_rate" not in
              do_apply(kind="mpt", issuer_distinct=True)[1]))
    add(check("apply_pre_keylet_fix_no_sequence_field",
              "fixIncludeKeyletFields off: entry inserted without "
              "sfSequence",
              "set_sequence_field" not in
              do_apply(fix_include_keylet=False)[1]
              and do_apply(fix_include_keylet=False)[0]
              == "tesSUCCESS"))
    add(check("apply_dir_full_ordering",
              "owner, destination, then issuer directory failure -> "
              "tecDIR_FULL with earlier effects kept and no count "
              "increment",
              do_apply(owner_dir_ok=False)[0] == "tecDIR_FULL"
              and do_apply(dest_dir_ok=False)[1][-1]
              == "owner_dir_insert"
              and do_apply(kind="issue", issuer_distinct=True,
                           issuer_dir_ok=False)[0] == "tecDIR_FULL"
              and do_apply(dest_dir_ok=False)[2] == 3))
    add(check("apply_lock_failure_and_issuer_sender",
              "token lock failure propagates after directory "
              "inserts; issuer equal to sender -> tecINTERNAL; "
              "neither increments the owner count",
              do_apply(kind="issue", lock_result="tecFROZEN")[0]
              == "tecFROZEN"
              and do_apply(kind="mpt", issuer_is_sender=True)[0]
              == "tecINTERNAL"
              and do_apply(kind="issue", lock_result="tecFROZEN")[2]
              == 3))

    # Full flow ordering.
    add(check("flow_format_precedes_flags_and_preflight",
              "missing sfAmount plus invalid flag: format_rejected, "
              "nothing else reached",
              apply_flow(present_fields=ALL_REQUIRED - {"sfAmount"},
                         flags=1) == ("format_rejected", ())))
    add(check("flow_flag_precedes_own_preflight",
              "invalid flag plus zero amount -> temINVALID_FLAG, own "
              "preflight not reached",
              apply_flow(flags=1, preflight_kwargs={"amount": 0})
              == ("temINVALID_FLAG", ())))
    add(check("flow_preflight_precedes_preclaim_and_apply",
              "missing times plus absent destination -> "
              "temBAD_EXPIRATION from preflight",
              apply_flow(preflight_kwargs={"cancel_after": None,
                                           "finish_after": None},
                         preclaim_kwargs={"dest_exists": False})
              == ("temBAD_EXPIRATION", ())))
    add(check("flow_generic_preclaim_failure_passthrough",
              "a generic preclaim failure propagates before own "
              "preclaim and doApply",
              apply_flow(generic_preclaim="terPRE_SEQ")
              == ("terPRE_SEQ", ())))
    add(check("flow_preclaim_blocks_apply_creation",
              "pseudo destination: tecNO_PERMISSION, no escrow "
              "inserted",
              apply_flow(preclaim_kwargs={"dest_pseudo": True})
              == ("tecNO_PERMISSION", ())))
    add(check("flow_full_success_creates_escrow",
              "valid XRP escrow end to end: tesSUCCESS, insert "
              "first, account update last",
              apply_flow()[0] == "tesSUCCESS"
              and apply_flow()[1][0] == "insert_escrow"
              and apply_flow()[1][-1] == "update_account"
              and "lock_token" in apply_flow(
                  preflight_kwargs={"kind": "issue"},
                  preclaim_kwargs={"kind": "issue"},
                  apply_kwargs={"kind": "issue"})[1]))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
