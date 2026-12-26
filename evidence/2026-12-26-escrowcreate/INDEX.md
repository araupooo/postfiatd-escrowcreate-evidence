# Claim index — EscrowCreate

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:70-77; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_required_fields_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:71-72; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_destination_or_amount_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `src/libxrpl/protocol/TxFormats.cpp:36,41; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_common_required_rejected` | format_rejected (modelling label, no TER) | verified |
| C4 | `include/xrpl/protocol/detail/transactions.macro:73-76; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_optional_fields_absent_ok` | format ok | verified |
| C5 | `include/xrpl/protocol/detail/transactions.macro:68; src/libxrpl/protocol/Permissions.cpp:158-160; src/xrpld/app/tx/detail/Escrow.h:27-50; src/xrpld/app/tx/detail/Transactor.h:375-379,416-420`; `gate_no_amendment_never_disabled` | tesSUCCESS, no type gate | verified |
| C6 | `src/xrpld/app/tx/detail/Escrow.cpp:122-126; include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_fix1543_low_bit_invalid` | temINVALID_FLAG | verified |
| C7 | `src/xrpld/app/tx/detail/Escrow.cpp:122-126; include/xrpl/protocol/TxFlags.h:60-63`; `flags_fix1543_universal_bits_pass` | tesSUCCESS | verified |
| C8 | `src/xrpld/app/tx/detail/Escrow.cpp:124-125`; `flags_pre_fix1543_any_flags_allowed` | tesSUCCESS, mask 0 | verified |
| C9 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C10 | `src/xrpld/app/tx/detail/Escrow.cpp:145-149`; `preflight_xrp_zero_or_negative_bad_amount` | temBAD_AMOUNT | verified |
| C11 | `src/xrpld/app/tx/detail/Escrow.cpp:131-149,193`; `preflight_xrp_positive_finish_only_passes` | tesSUCCESS | verified |
| C12 | `src/xrpld/app/tx/detail/Escrow.cpp:132-135`; `preflight_token_without_token_escrow_bad_amount` | temBAD_AMOUNT | verified |
| C13 | `src/xrpld/app/tx/detail/Escrow.cpp:96-98`; `preflight_issue_native_or_nonpositive_bad_amount` | temBAD_AMOUNT | verified |
| C14 | `src/xrpld/app/tx/detail/Escrow.cpp:97-103`; `preflight_issue_bad_currency_after_amount` | temBAD_CURRENCY; temBAD_AMOUNT masks | verified |
| C15 | `src/xrpld/app/tx/detail/Escrow.cpp:110-111`; `preflight_mpt_without_mptokens_v1_disabled` | temDISABLED | verified |
| C16 | `src/xrpld/app/tx/detail/Escrow.cpp:113-118`; `preflight_mpt_native_over_max_or_nonpositive` | temBAD_AMOUNT; positive passes | verified |
| C17 | `src/xrpld/app/tx/detail/Escrow.cpp:151-153`; `preflight_neither_time_bad_expiration` | temBAD_EXPIRATION | verified |
| C18 | `src/xrpld/app/tx/detail/Escrow.cpp:155-159`; `preflight_cancel_not_after_finish_bad_expiration` | temBAD_EXPIRATION; cancel=finish+1 passes | verified |
| C19 | `src/xrpld/app/tx/detail/Escrow.cpp:161-169`; `preflight_fix1571_cancel_only_no_condition_malformed` | temMALFORMED | verified |
| C20 | `src/xrpld/app/tx/detail/Escrow.cpp:161-169`; `preflight_fix1571_condition_satisfies_cancel_only` | tesSUCCESS | verified |
| C21 | `src/xrpld/app/tx/detail/Escrow.cpp:161-169`; `preflight_pre_fix1571_cancel_only_passes` | tesSUCCESS | verified |
| C22 | `src/xrpld/app/tx/detail/Escrow.cpp:171-184`; `preflight_condition_malformed` | temMALFORMED | verified |
| C23 | `src/xrpld/app/tx/detail/Escrow.cpp:186-190`; `preflight_condition_type_suite_gate` | temDISABLED without suite; passes with | verified |
| C24 | `src/xrpld/app/tx/detail/Escrow.cpp:131-159`; `preflight_amount_precedes_expiration_and_condition` | temBAD_AMOUNT | verified |
| C25 | `src/xrpld/app/tx/detail/Escrow.cpp:370-372,395`; `preclaim_dest_absent_no_dst` | tecNO_DST; XRP real dest tesSUCCESS | verified |
| C26 | `src/xrpld/app/tx/detail/Escrow.cpp:374-379`; `preclaim_pseudo_dest_no_permission` | tecNO_PERMISSION | verified |
| C27 | `src/xrpld/app/tx/detail/Escrow.cpp:370-393`; `preclaim_dest_checks_precede_token_helper` | tecNO_DST / tecNO_PERMISSION first | verified |
| C28 | `src/xrpld/app/tx/detail/Escrow.cpp:381-384`; `preclaim_token_without_token_escrow_disabled` | temDISABLED | verified |
| C29 | `src/xrpld/app/tx/detail/Escrow.cpp:212-215`; `preclaim_issue_issuer_is_account_no_permission` | tecNO_PERMISSION | verified |
| C30 | `src/xrpld/app/tx/detail/Escrow.cpp:218-222`; `preclaim_issue_issuer_absent_or_no_locking` | tecNO_ISSUER / tecNO_PERMISSION | verified |
| C31 | `src/xrpld/app/tx/detail/Escrow.cpp:225-228`; `preclaim_issue_no_trust_line` | tecNO_LINE | verified |
| C32 | `src/xrpld/app/tx/detail/Escrow.cpp:230-238`; `preclaim_issue_balance_sign_address_rule` | tecNO_PERMISSION on mismatch | verified |
| C33 | `src/xrpld/app/tx/detail/Escrow.cpp:240-248`; `preclaim_issue_require_auth_passthrough_order` | auth result propagates, account first | verified |
| C34 | `src/xrpld/app/tx/detail/Escrow.cpp:250-256`; `preclaim_issue_frozen_account_or_dest` | tecFROZEN | verified |
| C35 | `src/xrpld/app/tx/detail/Escrow.cpp:258-273`; `preclaim_issue_insufficient_funds_boundaries` | tecINSUFFICIENT_FUNDS; exact passes | verified |
| C36 | `src/xrpld/app/tx/detail/Escrow.cpp:266-277`; `preclaim_issue_precision_loss_last` | tecPRECISION_LOSS | verified |
| C37 | `src/xrpld/app/tx/detail/Escrow.cpp:295-309`; `preclaim_mpt_issuance_and_flag_checks` | tecOBJECT_NOT_FOUND / tecNO_PERMISSION | verified |
| C38 | `src/xrpld/app/tx/detail/Escrow.cpp:311-341`; `preclaim_mpt_token_auth_locked_transfer` | tecOBJECT_NOT_FOUND / auth / tecLOCKED / transfer | verified |
| C39 | `src/xrpld/app/tx/detail/Escrow.cpp:343-360`; `preclaim_mpt_insufficient_and_exact_pass` | tecINSUFFICIENT_FUNDS; exact passes | verified |
| C40 | `src/xrpld/app/tx/detail/Escrow.cpp:461-468; src/libxrpl/ledger/View.cpp:3955-3959`; `apply_fix1571_past_cancel_or_finish_no_permission` | tecNO_PERMISSION | verified |
| C41 | `src/xrpld/app/tx/detail/Escrow.cpp:461-490; src/libxrpl/ledger/View.cpp:3955-3959`; `apply_time_equality_fix1571_vs_pre_fix` | equality passes fix1571, fails pre-fix | verified |
| C42 | `src/xrpld/app/tx/detail/Escrow.cpp:461-494`; `apply_account_absent_tef_internal_after_times` | tecNO_PERMISSION, then tefINTERNAL | verified |
| C43 | `src/xrpld/app/tx/detail/Escrow.cpp:497-503`; `apply_insufficient_reserve_boundary` | tecINSUFFICIENT_RESERVE below reserve | verified |
| C44 | `src/xrpld/app/tx/detail/Escrow.cpp:505-510`; `apply_xrp_unfunded_boundary` | tecUNFUNDED; exact and token pass | verified |
| C45 | `src/xrpld/app/tx/detail/Escrow.cpp:513-520`; `apply_dest_absent_and_tag_needed` | tecNO_DST / tecDST_TAG_NEEDED | verified |
| C46 | `src/xrpld/app/tx/detail/Escrow.cpp:522-526`; `apply_disallow_xrp_deposit_auth_gate` | tecNO_TARGET only pre-depositAuth | verified |
| C47 | `src/xrpld/app/tx/detail/Escrow.cpp:531-612`; `apply_xrp_success_effects_order` | tesSUCCESS, owner count +1, update last | verified |
| C48 | `src/xrpld/app/tx/detail/Escrow.cpp:567-576`; `apply_self_send_no_destination_node` | no destination directory insert | verified |
| C49 | `src/xrpld/app/tx/detail/Escrow.cpp:547-552,578-590,595-607`; `apply_token_issuer_dir_and_transfer_rate` | rate set, issuer dir, lock_token | verified |
| C50 | `src/xrpld/app/tx/detail/Escrow.cpp:547-552,578-583`; `apply_mpt_no_issuer_dir_no_parity_rate_field` | no issuer dir, no rate field | verified |
| C51 | `src/xrpld/app/tx/detail/Escrow.cpp:542-545`; `apply_pre_keylet_fix_no_sequence_field` | no sfSequence effect | verified |
| C52 | `src/xrpld/app/tx/detail/Escrow.cpp:556-590,609-612`; `apply_dir_full_ordering` | tecDIR_FULL, no count increment | verified |
| C53 | `src/xrpld/app/tx/detail/Escrow.cpp:407-449,595-607`; `apply_lock_failure_and_issuer_sender` | lock result / tecINTERNAL | verified |
| C54 | `include/xrpl/protocol/detail/transactions.macro:72; src/xrpld/app/tx/detail/Transactor.h:425-429`; `flow_format_precedes_flags_and_preflight` | format_rejected | verified |
| C55 | `src/xrpld/app/tx/detail/Transactor.h:425-429; src/xrpld/app/tx/detail/Escrow.cpp:122-126`; `flow_flag_precedes_own_preflight` | temINVALID_FLAG | verified |
| C56 | `src/xrpld/app/tx/detail/Escrow.cpp:151-153,370-372; src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `flow_preflight_precedes_preclaim_and_apply` | temBAD_EXPIRATION | verified |
| C57 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `flow_generic_preclaim_failure_passthrough` | generic result passthrough | verified |
| C58 | `src/xrpld/app/tx/detail/Escrow.cpp:374-379,531-554`; `flow_preclaim_blocks_apply_creation` | tecNO_PERMISSION, no insert | verified |
| C59 | `src/xrpld/app/tx/detail/Escrow.cpp:129-612`; `flow_full_success_creates_escrow` | tesSUCCESS, insert first, update last | verified |
