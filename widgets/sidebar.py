from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QSlider, 
                             QGroupBox, QCheckBox, QFrame, QPushButton)
from PySide6.QtCore import Qt
from logic.i18n import tr

class Sidebar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(280)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(15)

        self.status_label = QLabel(tr("sidebar.no_image"))
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # GRUPA: KOREKTY PODSTAWOWE
        self.basic_group = QGroupBox(tr("sidebar.correction"))
        basic_vbox = QVBoxLayout(self.basic_group)

        # 1. Przycisk Auto-Korekta
        self.btn_auto_enhance = QPushButton(tr("sidebar.auto_correction"))
        self.btn_auto_enhance.setCursor(Qt.PointingHandCursor)
        self.btn_auto_enhance.setObjectName("ActionBtn") # Tutaj jest OK
        basic_vbox.addWidget(self.btn_auto_enhance)
        
        self.bright_slider = self._create_slider(basic_vbox, tr("sidebar.brightness"), 100, 0, 200)
        self.sat_slider = self._create_slider(basic_vbox, tr("sidebar.saturation"), 100, 0, 200)
        self.contrast_slider = self._create_slider(basic_vbox, tr("sidebar.contrast"), 100, 0, 200)
        self.sharp_slider = self._create_slider(basic_vbox, tr("sidebar.sharpness"), 100, 0, 300)
        
        layout.addWidget(self.basic_group)

        # GRUPA: EFEKTY SPECJALNE
        self.effects_group = QGroupBox(tr("sidebar.effects"))
        effects_vbox = QVBoxLayout(self.effects_group)

        self.blur_slider = self._create_slider(effects_vbox, tr("sidebar.blur"), 0, 0, 20)
        
        self.cb_sepia = QCheckBox(tr("sidebar.sepia"))
        self.cb_invert = QCheckBox(tr("sidebar.invert"))
        self.cb_motion = QCheckBox(tr("sidebar.motion"))
        
        effects_vbox.addWidget(self.cb_sepia)
        effects_vbox.addWidget(self.cb_invert)
        effects_vbox.addWidget(self.cb_motion)
        
        layout.addWidget(self.effects_group)
        layout.addStretch()

        # 2. Przycisk Reset (Teraz poprawnie!)
        self.btn_reset = QPushButton(tr("sidebar.reset"))
        self.btn_reset.setCursor(Qt.PointingHandCursor)
        self.btn_reset.setObjectName("ActionBtn") # <--- PRZENIESIONE TUTAJ
        layout.addWidget(self.btn_reset)

    def retranslate_ui(self):
        self.basic_group.setTitle(tr("sidebar.correction"))
        self.btn_auto_enhance.setText(tr("sidebar.auto_correction"))
        self.effects_group.setTitle(tr("sidebar.effects"))
        self.cb_sepia.setText(tr("sidebar.sepia"))
        self.cb_invert.setText(tr("sidebar.invert"))
        self.cb_motion.setText(tr("sidebar.motion"))
        self.btn_reset.setText(tr("sidebar.reset"))

        labels = (
            (self.bright_slider, "sidebar.brightness"),
            (self.sat_slider, "sidebar.saturation"),
            (self.contrast_slider, "sidebar.contrast"),
            (self.sharp_slider, "sidebar.sharpness"),
            (self.blur_slider, "sidebar.blur"),
        )
        for slider, key in labels:
            parent_layout = slider.parent().layout()
            slider_index = parent_layout.indexOf(slider)
            if slider_index > 0:
                item = parent_layout.itemAt(slider_index - 1)
                if item and item.widget():
                    item.widget().setText(tr(key))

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