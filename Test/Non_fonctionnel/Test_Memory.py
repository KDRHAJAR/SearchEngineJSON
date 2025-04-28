import time
import psutil
import os
from Views.MainWindow import MainWindow

def test_memory_usage_on_startup(qtbot):
    process = psutil.Process(os.getpid())

    mem_before = process.memory_info().rss / (1024 * 1024)  # en Mo

    start = time.perf_counter()
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    end = time.perf_counter()

    mem_after = process.memory_info().rss / (1024 * 1024)  # en Mo

    print(f"⏱️ Temps de démarrage : {end - start:.3f} secondes")
    print(f"📦 Mémoire utilisée avant : {mem_before:.2f} Mo")
    print(f"📦 Mémoire utilisée après  : {mem_after:.2f} Mo")
    print(f"📈 Augmentation mémoire    : {mem_after - mem_before:.2f} Mo")

    assert mem_after - mem_before < 200  # seuil arbitraire, à ajuster selon ton app
