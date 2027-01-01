import asyncio
import json
import runpy
import sys

from solders.keypair import Keypair

STAKE_POOL = 'Zg5YBPAk8RqBR9kaLLSoN5C8Uv7nErBz1WC63HTsCPR'


def test_rebalance_command_line(monkeypatch, tmp_path, capsys):
    staker = Keypair()
    keyfile = tmp_path / 'staker.json'
    keyfile.write_text(json.dumps(list(bytes(staker))))

    # only check the arguments, without connecting to a network
    monkeypatch.setattr(asyncio, 'run', lambda coroutine: coroutine.close())
    monkeypatch.setattr(sys, 'argv', ['bot/rebalance.py', STAKE_POOL, str(keyfile), '10.5'])
    runpy.run_path('bot/rebalance.py', run_name='__main__')

    output = capsys.readouterr().out
    assert f'Rebalancing stake pool {STAKE_POOL}' in output
    assert f'Staker public key: {staker.pubkey()}' in output
