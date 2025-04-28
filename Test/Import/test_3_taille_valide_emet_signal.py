import pytest
from Test.MyFixtures.Captureconfigsignal import *
from Test.MyFixtures.Getvue import get_vue

@pytest.mark.parametrize("taille", [1, 1000])
def test_taille_valide_emet_signal(get_vue,taille, capture_number_signal, capture_size_signal ):
    """test de la foncton emmetre"""
    config_view= get_vue("configuration")
    # capture le signal number
    number_recu, handler_number = capture_number_signal
    config_view.configNumberSignal.connect(handler_number)

    # capture le signal size
    size_recu, handler_size = capture_size_signal
    config_view.configSizeSignal.connect(handler_size)

    config_view.size_max_file.setText(str(taille))
    config_view.number_max_files.setText("1")


    config_view.emettre_config()

    assert number_recu == [1]
    assert size_recu == [taille]  # edit it so it has the same order