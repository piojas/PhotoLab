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

        self.status_label = QLabel("No image")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # GRUPA: KOREKTY PODSTAWOWE
        basic_group = QGroupBox("Correction")
        basic_vbox = QVBoxLayout(basic_group)

        # 1. Przycisk Auto-Korekta
        self.btn_auto_enhance = QPushButton("✨ Auto-Correction")
        self.btn_auto_enhance.setCursor(Qt.PointingHandCursor)
        self.btn_auto_enhance.setObjectName("ActionBtn") # Tutaj jest OK
        basic_vbox.addWidget(self.btn_auto_enhance)
        
        self.bright_slider = self._create_slider(basic_vbox, "Brightness", 100, 0, 200)
        self.sat_slider = self._create_slider(basic_vbox, "Saturation", 100, 0, 200)
        self.contrast_slider = self._create_slider(basic_vbox, "Contrast", 100, 0, 200)
        self.sharp_slider = self._create_slider(basic_vbox, "Sharpness", 100, 0, 300)
        
        layout.addWidget(basic_group)

        # GRUPA: EFEKTY SPECJALNE
        effects_group = QGroupBox("Effects")
        effects_vbox = QVBoxLayout(effects_group)

        self.blur_slider = self._create_slider(effects_vbox, "Blur", 0, 0, 20)
        
        self.cb_sepia = QCheckBox("Sepia Effect")
        self.cb_invert = QCheckBox("Negative (Inversion)")
        self.cb_motion = QCheckBox("Motion")
        
        effects_vbox.addWidget(self.cb_sepia)
        effects_vbox.addWidget(self.cb_invert)
        effects_vbox.addWidget(self.cb_motion)
        
        layout.addWidget(effects_group)
        layout.addStretch()

        # 2. Przycisk Reset (Teraz poprawnie!)
        self.btn_reset = QPushButton("Reset parameters")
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
        """Reset sliders to their default values without emitting signals."""
        # Sliders and their default values
        sliders = [
            (self.bright_slider, 100),
            (self.sat_slider, 100),
            (self.contrast_slider, 100),
            (self.sharp_slider, 100),
            (self.blur_slider, 0)
        ]
        
        for slider, value in sliders:
            slider.blockSignals(True)  # Block valueChanged events
            slider.setValue(value)
            slider.blockSignals(False) # Unblock events
            
        # Reset checkboxes too
        self.cb_sepia.blockSignals(True)
        self.cb_sepia.setChecked(False)
        self.cb_sepia.blockSignals(False)
        
        self.cb_invert.blockSignals(True)
        self.cb_invert.setChecked(False)
        self.cb_invert.blockSignals(False)

        self.cb_motion.blockSignals(True)
        self.cb_motion.setChecked(False)
        self.cb_motion.blockSignals(False)