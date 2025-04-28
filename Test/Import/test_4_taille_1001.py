from PySide6.QtWidgets import QMessageBox
from Test.MyFixtures.Captureconfigsignal import *
from Test.MyFixtures.Getvue import get_vue

def test_taille_1001(mocker,get_vue, capture_number_signal, capture_size_signal ):
    """test de la foncton emmetre"""
    config_view = get_vue("configuration")

    # capture le signal number
    number_recu, handler_number = capture_number_signal
    config_view.configNumberSignal.connect(handler_number)

    # capture le signal size
    size_recu, handler_size = capture_size_signal
    config_view.configSizeSignal.connect(handler_size)


    mock_warning = mocker.patch.object(QMessageBox, "warning")

    #j'entre la valeur invalide dans le champ size
    config_view.size_max_file.setText("1001")
    config_view.number_max_files.setText("10")  # valeur valide


    config_view.emettre_config()

    assert number_recu == []
    assert size_recu == []

    mock_warning.assert_called_once_with(
        config_view,
        "Taille invalide",
        "La taille maximale doit être entre 1 et 1000 Mo."
    )
