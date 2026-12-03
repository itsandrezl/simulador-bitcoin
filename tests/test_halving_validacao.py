import pytest

from src.blockchain import SimpleBlockchain


@pytest.mark.parametrize("valor", [0, -1, -10])
def test_recusa_blocks_per_halving_invalido(valor):
    with pytest.raises(ValueError):
        SimpleBlockchain(blocks_per_halving=valor)


def test_aceita_blocks_per_halving_valido():
    bc = SimpleBlockchain(blocks_per_halving=10)
    assert bc.blocks_per_halving == 10