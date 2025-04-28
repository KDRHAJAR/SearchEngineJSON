import pytest
from PySide6.QtCore import Qt
from Views.MainWindow import MainWindow


@pytest.fixture
def get_vue(qtbot):
    def _get_vue(name):
        win = MainWindow()
        qtbot.addWidget(win)
        win.show()

        if name == "configuration":
            qtbot.mouseClick(win.menu.ConfigurationButton, Qt.LeftButton)
            return win.config_view
        elif name == "import":
            qtbot.mouseClick(win.menu.ImportButton, Qt.LeftButton)
            return win.import_view
        elif name=="filter":
            qtbot.mouseClick(win.menu.FiltresButton,Qt.LeftButton)
            return win.filterview
        else:
            raise ValueError(f"Vue inconnue : {name}")

    return _get_vue
