

import pytest
from Test.MyFixtures.Captureconfigsignal import capture_number_signal, capture_size_signal
from Test.MyFixtures.Getvue import get_vue


@pytest.mark.parametrize("nombre", [1, 2000])
      #test la fonction emmettre
def test_nombre_valide_emet_signal(get_vue,nombre, capture_number_signal, capture_size_signal ):
    config_view = get_vue("configuration")

    # capture le signal number
    number_recu, handler_number = capture_number_signal
    config_view.configNumberSignal.connect(handler_number)

    # capture le signal size
    size_recu, handler_size = capture_size_signal
    config_view.configSizeSignal.connect(handler_size)

    config_view.size_max_file.setText("100")
    config_view.number_max_files.setText(str(nombre))

    config_view.emettre_config()
    # assertions indépendantes
    assert number_recu == [nombre]
    assert size_recu == [100] #edit it so it has the same order


