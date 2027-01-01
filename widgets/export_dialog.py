from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QSlider, QComboBox, QGroupBox, QSpinBox, QCheckBox)
from PySide6.QtCore import Qt, QSettings
from logic.processor import ImageProcessor
from logic.i18n import tr

class ExportDialog(QDialog):
    def __init__(self, parent=None, current_img=None, title=None):
        super().__init__(parent)
        self.setWindowTitle(title or tr("crop_dialog.title"))
        self.setFixedWidth(440)
        self.img = current_img
        self.init_ui()

        settings = QSettings("PhotoLab", "ModularPro")
        val_width = int(settings.value("export_width", 1920))
        val_quality = int(settings.value("export_quality", 85))
        val_format = settings.value("export_format", "WebP")

        self.width_spin.blockSignals(True)
        self.quality_slider.blockSignals(True)
        self.format_combo.blockSignals(True)

        self.width_spin.setValue(val_width)
        self.quality_slider.setValue(val_quality)
        idx = self.format_combo.findText(val_format)
        if idx >= 0:
            self.format_combo.setCurrentIndex(idx)

        self.width_spin.blockSignals(False)
        self.quality_slider.blockSignals(False)
        self.format_combo.blockSignals(False)
        self.update_estimate()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        preset_group = QGroupBox(tr("export.business_presets"))
        preset_layout = QHBoxLayout(preset_group)
        self.presets_data = {"FB/IG": 1080, "Web HD": 1920, "Print": 4000, "Full": 0}

        for name, w in self.presets_data.items():
            btn = QPushButton(name)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda ch=False, width=w: self.set_width(width))
            preset_layout.addWidget(btn)
        layout.addWidget(preset_group)

        form = QVBoxLayout()
        form.setSpacing(8)
        form.addWidget(QLabel(tr("export.width")))
        self.width_spin = QSpinBox()
        self.width_spin.setRange(0, 10000)
        self.width_spin.setSuffix(" px (0 = original)" if tr("export.width").startswith("Output") else " px (0 = oryginał)")
        self.width_spin.valueChanged.connect(self.update_estimate)
        form.addWidget(self.width_spin)

        form.addWidget(QLabel(tr("export.format")))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["WebP", "JPG", "PNG", "TIFF", "BMP"])
        self.format_combo.currentIndexChanged.connect(self.update_estimate)
        form.addWidget(self.format_combo)

        self.quality_label = QLabel(tr("export.quality", quality=85))
        form.addWidget(self.quality_label)
        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setRange(10, 100)
        self.quality_slider.setValue(85)
        self.quality_slider.valueChanged.connect(self.update_quality_label)
        form.addWidget(self.quality_slider)

        self.cb_watermark = QCheckBox(tr("export.watermark"))
        form.addWidget(self.cb_watermark)
        layout.addLayout(form)

        self.size_label = QLabel(tr("export.size_preview", size=0))
        self.size_label.setAlignment(Qt.AlignCenter)
        self.size_label.setStyleSheet("""
            QLabel { color: #2ecc71; font-size: 15px; background: rgba(46, 204, 113, 0.1);
                     border-radius: 5px; padding: 12px; border: 1px solid rgba(46, 204, 113, 0.3); }
        """)
        layout.addWidget(self.size_label)

        btns = QHBoxLayout()
        btns.setSpacing(10)

        self.btn_cancel = QPushButton(tr("export.cancel"))
        self.btn_cancel.setMinimumHeight(40)
        self.btn_cancel.clicked.connect(self.reject)

        self.btn_save = QPushButton(tr("export.save"))
        self.btn_save.setMinimumHeight(40)
        self.btn_save.setCursor(Qt.PointingHandCursor)
        self.btn_save.clicked.connect(self.accept)

        btns.addWidget(self.btn_cancel, 1)
        btns.addWidget(self.btn_save, 1)
        layout.addLayout(btns)

    def update_quality_label(self, val):
        self.quality_label.setText(tr("export.quality", quality=val))
        self.update_estimate()

    def set_width(self, w):
        self.width_spin.setValue(w)

    def update_estimate(self):
        if not self.img:
            return
        w = self.width_spin.value()
        q = self.quality_slider.value()
        fmt = self.format_combo.currentText()
        size = ImageProcessor.get_size_estimate(self.img, w, q, fmt)
        self.size_label.setText(tr("export.size_preview", size=size))

    def get_settings(self):
        return {
            "width": self.width_spin.value(),
            "quality": self.quality_slider.value(),
            "format": self.format_combo.currentText(),
            "watermark": self.cb_watermark.isChecked()
        }