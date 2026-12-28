from typing import Optional

import pytest
from solders.pubkey import Pubkey

from stake_pool.state import Fee, StakePool

FEE = Fee(numerator=3, denominator=1_000)
NEXT_FEE = Fee(numerator=5, denominator=1_000)


def encode_u64(value: int) -> bytes:
    return value.to_bytes(8, 'little')


def encode_fee(fee: Fee) -> bytes:
    return encode_u64(fee.denominator) + encode_u64(fee.numerator)


def encode_next_fee(epochs: int) -> bytes:
    return bytes([epochs]) + encode_fee(NEXT_FEE) if epochs else bytes([0])


def encode_optional_pubkey(pubkey: Optional[Pubkey]) -> bytes:
    return bytes([1]) + bytes(pubkey) if pubkey else bytes([0])


def encode_stake_pool(optional_pubkey: Optional[Pubkey], next_fee_epochs: int) -> bytes:
    data = b''.join([
        bytes([1]),  # account type
        bytes(3 * 32),  # manager, staker, stake deposit authority
        bytes([255]),  # stake withdraw bump seed
        bytes(5 * 32),  # validator list, reserve, mint, manager fee account, token program
        bytes(3 * 8),  # total lamports, pool token supply, last update epoch
        bytes(48),  # lockup
        encode_fee(FEE),
        encode_next_fee(next_fee_epochs),
        encode_optional_pubkey(optional_pubkey),  # preferred deposit validator
        encode_optional_pubkey(optional_pubkey),  # preferred withdraw validator
        encode_fee(FEE),
        encode_fee(FEE),
        encode_next_fee(next_fee_epochs),
        bytes([10]),  # stake referral fee
        encode_optional_pubkey(optional_pubkey),  # sol deposit authority
        encode_fee(FEE),
        bytes([20]),  # sol referral fee
        encode_optional_pubkey(optional_pubkey),  # sol withdraw authority
        encode_fee(FEE),
        encode_next_fee(next_fee_epochs),
        encode_u64(123),  # last epoch pool token supply
        encode_u64(456),  # last epoch total lamports
    ])
    return data.ljust(611, b'\0')


@pytest.mark.parametrize('optional_pubkey', [None, Pubkey([7] * 32)])
def test_decode_optional_pubkeys(optional_pubkey):
    stake_pool = StakePool.decode(encode_stake_pool(optional_pubkey, 0))
    assert stake_pool.preferred_deposit_validator == optional_pubkey
    assert stake_pool.preferred_withdraw_validator == optional_pubkey
    assert stake_pool.sol_deposit_authority == optional_pubkey
    assert stake_pool.sol_withdraw_authority == optional_pubkey
    assert stake_pool.last_epoch_total_lamports == 456


@pytest.mark.parametrize('epochs', [0, 1, 2])
def test_decode_next_fees(epochs):
    next_fee = NEXT_FEE if epochs else None
    stake_pool = StakePool.decode(encode_stake_pool(None, epochs))
    assert stake_pool.next_epoch_fee == next_fee
    assert stake_pool.next_stake_withdrawal_fee == next_fee
    assert stake_pool.next_sol_withdrawal_fee == next_fee
    assert stake_pool.stake_referral_fee == 10
    assert stake_pool.sol_referral_fee == 20
    assert stake_pool.last_epoch_pool_token_supply == 123
    assert stake_pool.last_epoch_total_lamports == 456
