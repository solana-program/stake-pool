from typing import Optional

from solders.instruction import AccountMeta
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.sysvar import CLOCK, STAKE_HISTORY
from spl.token.constants import TOKEN_PROGRAM_ID

from stake.constants import STAKE_PROGRAM_ID
from stake_pool.constants import STAKE_POOL_PROGRAM_ID
from stake_pool.instructions import WithdrawSolParams, withdraw_sol


def _withdraw_sol_params(sol_withdraw_authority: Optional[Pubkey] = None) -> WithdrawSolParams:
    return WithdrawSolParams(
        program_id=STAKE_POOL_PROGRAM_ID,
        stake_pool=Keypair().pubkey(),
        withdraw_authority=Keypair().pubkey(),
        source_transfer_authority=Keypair().pubkey(),
        source_pool_account=Keypair().pubkey(),
        reserve_stake=Keypair().pubkey(),
        destination_system_account=Keypair().pubkey(),
        manager_fee_account=Keypair().pubkey(),
        pool_mint=Keypair().pubkey(),
        clock_sysvar=CLOCK,
        stake_history_sysvar=STAKE_HISTORY,
        stake_program_id=STAKE_PROGRAM_ID,
        token_program_id=TOKEN_PROGRAM_ID,
        amount=1_000_000,
        sol_withdraw_authority=sol_withdraw_authority,
    )


def test_withdraw_sol_without_sol_withdraw_authority() -> None:
    ix = withdraw_sol(_withdraw_sol_params())
    assert len(ix.accounts) == 12


def test_withdraw_sol_with_sol_withdraw_authority() -> None:
    authority = Keypair().pubkey()
    ix = withdraw_sol(_withdraw_sol_params(sol_withdraw_authority=authority))
    assert len(ix.accounts) == 13
    assert ix.accounts[12] == AccountMeta(pubkey=authority, is_signer=True, is_writable=False)
