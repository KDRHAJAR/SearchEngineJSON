from datetime import datetime

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtGui import QPixmap
from PySide6.QtCore import QSize, Qt

from Config.CheminIcons import *
from Utils.Create_Button import cree_button
from Utils.Load_Qss import load_qss


class SideBarView(QWidget):
    def __init__(self):
        super().__init__()
        self.FiltresButton = None
        self.VisualizationButton = None
        self.StatisticsButton = None
        self.ImportButton = None
        self.ConfigurationButton = None
        self.setStyleSheet("background-color: white;")
        self.style_sheet = load_qss("Sidebar.qss")
        self.setStyleSheet(self.style_sheet)
        self.setup_ui()

    def setup_ui(self):

        main_layout = QVBoxLayout()

        main_layout.addWidget(self.Logo_Create())
        main_layout.addSpacing(136)
        main_layout.addWidget(self.create_menu_buttons())
        main_layout.addStretch()
        main_layout.addWidget(self.create_footer())
        self.setLayout(main_layout)

    def Logo_Create(self):
        logo = QLabel()
        chemin_logo = os.path.join(image_path, "Logo.pdf")
        logo.setPixmap(QPixmap(chemin_logo))
        logo.setFixedSize(164,70)
        logo.setScaledContents(True)
        return logo

    def create_menu_buttons(self):
        button_widget = QWidget()
        layout = QVBoxLayout()
        label=QLabel("Outils")
        layout.addWidget(label)
        layout.addSpacing(3)

        self.ConfigurationButton = cree_button("Configuration", "configuration.svg",240,40)
        self.ConfigurationButton.setObjectName("style")

        self.ImportButton = cree_button("Import", "import.svg",240,40)
        self.ImportButton.setObjectName("style")



        self.StatisticsButton = cree_button("Statistics", "statistics.svg",240,40)
        self.StatisticsButton.setObjectName("style")

        self.VisualizationButton = cree_button("Visualization", "visualize.svg",240,40)
        self.VisualizationButton.setObjectName("style")

        self.FiltresButton = cree_button("Filtre", "filter.svg",240,40)
        self.FiltresButton.setObjectName("style")
        for btn in [
            self.ConfigurationButton,
            self.ImportButton]:
            btn.setStyleSheet(self.style_sheet)
            btn.setIconSize(QSize(24, 24))
            layout.addWidget(btn)

        layout.addSpacing(30)
        label = QLabel("Analyse")
        layout.addWidget(label)
        layout.addSpacing(3)

        for btn in [
            self.StatisticsButton,
            self.VisualizationButton,
            self.FiltresButton,

        ]:
            btn.setStyleSheet(self.style_sheet)
            btn.setIconSize(QSize(24, 24))
            layout.addWidget(btn)

        button_widget.setLayout(layout)
        return button_widget



    def create_footer(self):
        current_year = datetime.now().year  # ← récupère l’année actuelle
        footer = QLabel(f"©{current_year} Groupe Onepoint. Tous droits réservés.")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet(self.style_sheet)
        return footer

