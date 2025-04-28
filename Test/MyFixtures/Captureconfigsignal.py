import pytest


@pytest.fixture
def capture_number_signal():
    signal_recu = []
    return signal_recu, lambda v: signal_recu.append(v)

@pytest.fixture
def capture_size_signal():
    signal_recu = []
    return signal_recu, lambda v: signal_recu.append(v)