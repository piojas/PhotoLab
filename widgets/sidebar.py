from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider,
                             QGroupBox, QCheckBox, QPushButton, QToolButton)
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

        # Basic corrections group
        self.basic_group = QGroupBox(tr("sidebar.correction"))
        basic_vbox = QVBoxLayout(self.basic_group)

        # Auto-enhance action
        self.btn_auto_enhance = QPushButton(tr("sidebar.auto_correction"))
        self.btn_auto_enhance.setCursor(Qt.PointingHandCursor)
        self.btn_auto_enhance.setObjectName("ActionBtn")
        basic_vbox.addWidget(self.btn_auto_enhance)
        
        self.bright_slider = self._create_slider(basic_vbox, tr("sidebar.brightness"), 100, 0, 200)
        self.sat_slider = self._create_slider(basic_vbox, tr("sidebar.saturation"), 100, 0, 200)
        self.contrast_slider = self._create_slider(basic_vbox, tr("sidebar.contrast"), 100, 0, 200)
        self.sharp_slider = self._create_slider(basic_vbox, tr("sidebar.sharpness"), 100, 0, 300)
        
        layout.addWidget(self.basic_group)

        # Special effects group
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

        # Transform tools group
        self.transform_group = QGroupBox(tr("toolbar.tools"))
        transform_layout = QHBoxLayout(self.transform_group)
        transform_layout.setContentsMargins(8, 8, 8, 8)
        transform_layout.setSpacing(6)

        transform_actions = (
            ("rotate_left", "↶", "toolbar.rotate_left"),
            ("rotate_right", "↷", "toolbar.rotate_right"),
            ("flip_horizontal", "↔", "toolbar.flip_horizontal"),
            ("flip_vertical", "↕", "toolbar.flip_vertical"),
            ("crop", "◩", "toolbar.crop"),
        )
        self.transform_buttons = {}
        for name, symbol, tooltip_key in transform_actions:
            button = QToolButton()
            button.setText(symbol)
            button.setToolTip(tr(tooltip_key))
            button.setAutoRaise(True)
            button.setFixedSize(40, 36)
            button.setEnabled(False)
            transform_layout.addWidget(button)
            self.transform_buttons[name] = (button, tooltip_key)

        layout.addWidget(self.transform_group)
        layout.addStretch()

        # Reset parameters action
        self.btn_reset = QPushButton(tr("sidebar.reset"))
        self.btn_reset.setCursor(Qt.PointingHandCursor)
        self.btn_reset.setObjectName("ActionBtn")
        layout.addWidget(self.btn_reset)

    def retranslate_ui(self):
        self.basic_group.setTitle(tr("sidebar.correction"))
        self.transform_group.setTitle(tr("toolbar.tools"))
        for button, tooltip_key in self.transform_buttons.values():
            button.setToolTip(tr(tooltip_key))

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

    def set_transform_callbacks(self, callbacks):
        for name, callback in callbacks.items():
            button, _ = self.transform_buttons[name]
            button.clicked.connect(callback)

    def set_transform_actions_enabled(self, enabled):
        for button, _ in self.transform_buttons.values():
            button.setEnabled(enabled)