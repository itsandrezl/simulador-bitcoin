"""Lógica da blockchain didática (sem dependência de Streamlit)."""

from dataclasses import dataclass, asdict
from time import time
import hashlib
import json
import math
from typing import List, Optional, Dict, Any

BLOCKS_PER_HALVING = 10        # A partir de 10 blocos minerados, a recompensa é cortada pela metade, exemplo: 50/25/12,5...
INITIAL_REWARD = 50.0          # Recompensa inicial implementada pelo Satoshi Nakamoto.
MAX_SUPPLY = 21_000_000.0      # 21 milhões, esse valor é o máximo de bitcoin's que podem ser minerados.


@dataclass
class Block:
    index: int
    previous_hash: str
    timestamp: float
    data: str
    nonce: int = 0
    reward: float = 0.0
    hash: str = ""

    def compute_hash(self) -> str:
        payload = json.dumps({
            "index": self.index,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "data": self.data,
            "nonce": self.nonce,
            "reward": self.reward
        }, sort_keys=True).encode()
        return hashlib.sha256(payload).hexdigest()

    def finalize_hash(self):
        self.hash = self.compute_hash()


class SimpleBlockchain:
    def __init__(self, blocks_per_halving: int = BLOCKS_PER_HALVING):
        if blocks_per_halving < 1:
            raise ValueError("blocks_per_halving deve ser >= 1")
        self.blocks_per_halving = blocks_per_halving
        self.chain: List[Block] = []
        self.create_genesis()

    def create_genesis(self):
        genesis = Block(
            index=1,
            previous_hash="0",
            timestamp=time(),
            data="Bloco Gênesis - Início da cadeia",
            nonce=0,
            reward=0.0
        )
        genesis.finalize_hash()
        self.chain = [genesis]

    # número de blocos minerados (excluindo o gênesis)
    @property
    def blocks_mined(self) -> int:
        return max(len(self.chain) - 1, 0)

    def current_reward(self) -> float:
        # quantos halvings já aconteceram (descontando o gênesis)
        halving_count = math.floor(self.blocks_mined / self.blocks_per_halving)
        if halving_count >= 64:
            return 0.0
        return INITIAL_REWARD / (2 ** halving_count)

    def total_supply(self) -> float:
        # Soma apenas as recompensas dos blocos após o gênesis.
        return sum(block.reward for block in self.chain[1:])

    def get_last_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, data: str, reward: float) -> Block:
        last = self.get_last_block()
        new_block = Block(
            index=len(self.chain) + 1,
            previous_hash=last.hash,
            timestamp=time(),
            data=data,
            nonce=0,
            reward=reward
        )
        self.chain.append(new_block)
        return new_block

    def proof_of_work(self, block: Block, difficulty: int, max_nonce: Optional[int] = None) -> Block:
        if max_nonce is None:
            max_nonce = 10**9
        block.nonce = 0
        computed = block.compute_hash()
        target_prefix = "0" * difficulty
        while not computed.startswith(target_prefix) and block.nonce < max_nonce:
            block.nonce += 1
            computed = block.compute_hash()
        block.hash = computed
        return block

    def to_list_of_dicts(self) -> List[Dict[str, Any]]:
        return [asdict(b) for b in self.chain]

    def export_json(self) -> str:
        return json.dumps(self.to_list_of_dicts(), indent=2)

    def import_from_list(self, data: List[Dict[str, Any]]):
        loaded = []
        for item in data:
            b = Block(**item)
            loaded.append(b)
        self.chain = loaded