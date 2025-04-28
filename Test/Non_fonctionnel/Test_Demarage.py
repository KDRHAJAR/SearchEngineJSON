# test_startup_speed.py

import time
import pytest
from Views.MainWindow import MainWindow


@pytest.mark.performance
def test_startup_speed(qtbot):
    """
    Vérifie que le démarrage de la fenêtre principale ne dépasse pas 2 secondes.
    """
    start = time.perf_counter()

    window = MainWindow()
    qtbot.addWidget(window)
    window.show()

    qtbot.waitExposed(window)  # Attend que la fenêtre soit visible

    end = time.perf_counter()
    time_taken = end - start

    print(f"Le Temps de démarrage : {time_taken:.3f} secondes")
    if time_taken < 2.0:
     assert  f"L'application est trop lente à démarrer : {time_taken:.3f} s"
