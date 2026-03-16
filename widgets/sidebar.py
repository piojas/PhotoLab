from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QSlider, 
                             QGroupBox, QCheckBox, QFrame, QPushButton)
from PySide6.QtCore import Qt

class Sidebar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(280)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(15)

        self.status_label = QLabel("Brak zdjęcia")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # GRUPA: KOREKTY PODSTAWOWE
        basic_group = QGroupBox("Korekta")
        basic_vbox = QVBoxLayout(basic_group)

        # 1. Przycisk Auto-Korekta
        self.btn_auto_enhance = QPushButton("✨ Auto-Korekta")
        self.btn_auto_enhance.setCursor(Qt.PointingHandCursor)
        self.btn_auto_enhance.setObjectName("ActionBtn") # Tutaj jest OK
        basic_vbox.addWidget(self.btn_auto_enhance)
        
        self.bright_slider = self._create_slider(basic_vbox, "Jasność", 100, 0, 200)
        self.sat_slider = self._create_slider(basic_vbox, "Nasycenie", 100, 0, 200)
        self.contrast_slider = self._create_slider(basic_vbox, "Kontrast", 100, 0, 200)
        self.sharp_slider = self._create_slider(basic_vbox, "Ostrość", 100, 0, 300)
        
        layout.addWidget(basic_group)

        # GRUPA: EFEKTY SPECJALNE
        effects_group = QGroupBox("Efekty")
        effects_vbox = QVBoxLayout(effects_group)

        self.blur_slider = self._create_slider(effects_vbox, "Rozmycie", 0, 0, 20)
        
        self.cb_sepia = QCheckBox("Efekt Sepii")
        self.cb_invert = QCheckBox("Negatyw (Inwersja)")
        self.cb_motion = QCheckBox("Poruszenie")
        
        effects_vbox.addWidget(self.cb_sepia)
        effects_vbox.addWidget(self.cb_invert)
        effects_vbox.addWidget(self.cb_motion)
        
        layout.addWidget(effects_group)
        layout.addStretch()

        # 2. Przycisk Reset (Teraz poprawnie!)
        self.btn_reset = QPushButton("Resetuj parametry")
        self.btn_reset.setCursor(Qt.PointingHandCursor)
        self.btn_reset.setObjectName("ActionBtn") # <--- PRZENIESIONE TUTAJ
        layout.addWidget(self.btn_reset)

    def _create_slider(self, layout, label, default, mn, mx):
        layout.addWidget(QLabel(label))
        s = QSlider(Qt.Horizontal)
        s.setRange(mn, mx)
        s.setValue(default)
        layout.addWidget(s)
        return s

    def reset_sliders_silent(self):
        """Resetuje suwaki do wartości domyślnych bez wywoływania sygnałów."""
        # Lista suwaków i ich wartości domyślnych
        sliders = [
            (self.bright_slider, 100),
            (self.sat_slider, 100),
            (self.contrast_slider, 100),
            (self.sharp_slider, 100),
            (self.blur_slider, 0)
        ]
        
        for slider, value in sliders:
            slider.blockSignals(True)  # Blokujemy sygnał valueChanged
            slider.setValue(value)
            slider.blockSignals(False) # Odblokowujemy
            
        # Resetuj też checkboxy
        self.cb_sepia.blockSignals(True)
        self.cb_sepia.setChecked(False)
        self.cb_sepia.blockSignals(False)
        
        self.cb_invert.blockSignals(True)
        self.cb_invert.setChecked(False)
        self.cb_invert.blockSignals(False)

        self.cb_motion.blockSignals(True)
        self.cb_motion.setChecked(False)
        self.cb_motion.blockSignals(False)