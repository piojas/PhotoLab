import sys, os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication, QMainWindow, QHBoxLayout, QWidget, QFileDialog
from PySide6.QtGui import QPixmap, QImage, QKeyEvent, QActionGroup
from PySide6.QtCore import Qt, QRect, QTimer, QSettings
from PIL import Image
from natsort import natsorted

from widgets.sidebar import Sidebar
from widgets.viewer import CropLabel
from logic.processor import ImageProcessor
from logic.settings_manager import AppSettings
from logic.actions import PhotoActions
from logic.i18n import AVAILABLE_LANGUAGES, set_language, tr

class PhotoLab(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PhotoLab")
        self.resize(1200, 800)

        # 1. Use a consistent QSettings namespace
        self.settings = QSettings("PhotoLab", "ModularPro")
        set_language(self.settings.value("language", "en"))
        
        # 2. Load the theme before building the UI
        self.current_theme_mode = self.settings.value("theme_mode", "Dark")

        self.original_image = None
        self.processed_image = None
        self.file_list, self.current_index = [], -1
        self.folder_path = ""
        self.history, self.redo_stack = [], []

        # 3. Build the UI after the theme mode is known
        self.init_ui()

        # 4. Apply the stylesheet immediately
        AppSettings.apply_theme(self, self.current_theme_mode)
        
        # 5. Restore the previous folder
        last_folder = self.settings.value("last_folder")
        if last_folder and os.path.exists(last_folder):
            QTimer.singleShot(100, lambda: self.open_folder(last_folder))

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        self.main_layout = QHBoxLayout(central)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 1. Initialize components
        self.sidebar = Sidebar()
        self.viewer = CropLabel(tr("label.load_image"), self)
        self.viewer.setMouseTracking(True)
        
        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.viewer, 1)

        # 2. Configure focus policy for interactive controls
        interactive_widgets = [
            self.sidebar.bright_slider, self.sidebar.sat_slider,
            self.sidebar.contrast_slider, self.sidebar.sharp_slider,
            self.sidebar.blur_slider, self.sidebar.cb_sepia,
            self.sidebar.cb_invert, self.sidebar.cb_motion,
            self.sidebar.btn_auto_enhance, self.sidebar.btn_reset
        ]
        for widget in interactive_widgets:
            widget.setFocusPolicy(Qt.NoFocus)

        # 3. Connect adjustment and filter signals
        sliders = [
            self.sidebar.bright_slider, self.sidebar.sat_slider,
            self.sidebar.contrast_slider, self.sidebar.sharp_slider,
            self.sidebar.blur_slider
        ]
        for s in sliders:
            s.sliderReleased.connect(self.update_image)

        # 4. Connect checkboxes and buttons
        self.sidebar.cb_sepia.stateChanged.connect(self.update_image)
        self.sidebar.cb_invert.stateChanged.connect(self.update_image)
        self.sidebar.cb_motion.stateChanged.connect(self.update_image)
        self.sidebar.btn_auto_enhance.clicked.connect(self.auto_enhance_action)
        self.sidebar.btn_reset.clicked.connect(self.reset_sliders)
        
        # 5. Set up menus and sidebar image tools
        self.setup_menu()
        self.sidebar.set_transform_callbacks({
            "rotate_left": lambda: self.apply_transform("rotate_left"),
            "rotate_right": lambda: self.apply_transform("rotate_right"),
            "flip_horizontal": lambda: self.apply_transform("flip_horizontal"),
            "flip_vertical": lambda: self.apply_transform("flip_vertical"),
            "crop": self.apply_crop,
        })
        self.status_bar = self.statusBar()
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()

    def reset_sliders(self):
        # Block signals to avoid refreshing the image multiple times
        sliders = [self.sidebar.bright_slider, self.sidebar.sat_slider, 
                   self.sidebar.contrast_slider, self.sidebar.sharp_slider,
                   self.sidebar.blur_slider]
        
        for s in sliders:
            s.blockSignals(True)
            # Use 100 for corrections and 0 for blur
            s.setValue(100 if s != self.sidebar.blur_slider else 0)
            s.blockSignals(False)
            
        self.sidebar.cb_sepia.setChecked(False)
        self.sidebar.cb_invert.setChecked(False)
        self.sidebar.cb_motion.setChecked(False)
        
        self.update_image()

    def setup_menu(self):
        bar = self.menuBar()
        bar.clear()

        self._setup_file_menu(bar)
        self._setup_edit_menu(bar)
        self._setup_view_menu(bar)
        self._setup_language_menu(bar)
        self._setup_help_menu(bar)

    def _setup_file_menu(self, bar):
        file_menu = bar.addMenu(tr("menu.file"))
        open_act = file_menu.addAction(tr("action.open_folder"))
        open_act.setShortcut("Ctrl+O")
        open_act.setShortcutContext(Qt.WindowShortcut)
        open_act.triggered.connect(self.open_folder)
        file_menu.addSeparator()

        exp_act = file_menu.addAction(tr("action.export_single"))
        exp_act.setShortcut("Ctrl+E")
        exp_act.setShortcutContext(Qt.WindowShortcut)
        exp_act.triggered.connect(lambda: PhotoActions.run_export(self, tr("crop_dialog.export_single")))

        batch_act = file_menu.addAction(tr("action.export_batch"))
        batch_act.setShortcut("Ctrl+B")
        batch_act.setShortcutContext(Qt.WindowShortcut)
        batch_act.triggered.connect(lambda: PhotoActions.run_batch_export(self, tr("crop_dialog.export_batch")))
        file_menu.addSeparator()
        file_menu.addAction(tr("action.exit")).triggered.connect(self.close)

    def _setup_edit_menu(self, bar):
        edit_menu = bar.addMenu(tr("menu.edit"))

        undo_act = edit_menu.addAction(tr("action.undo"))
        undo_act.setShortcut("Ctrl+Z")
        undo_act.setShortcutContext(Qt.WindowShortcut)
        undo_act.triggered.connect(self.undo)

        redo_act = edit_menu.addAction(tr("action.redo"))
        redo_act.setShortcut("Ctrl+Shift+Z")
        redo_act.setShortcutContext(Qt.WindowShortcut)
        redo_act.triggered.connect(self.redo)

        edit_menu.addSeparator()
        crop_act = edit_menu.addAction(tr("action.crop"))
        crop_act.setShortcut("Return")
        crop_act.setShortcutContext(Qt.WindowShortcut)
        crop_act.triggered.connect(self.apply_crop)

        rotate_left_act = edit_menu.addAction(tr("action.rotate_left"))
        rotate_left_act.setShortcut("Ctrl+[")
        rotate_left_act.setShortcutContext(Qt.WindowShortcut)
        rotate_left_act.triggered.connect(lambda: self.apply_transform("rotate_left"))

        rotate_right_act = edit_menu.addAction(tr("action.rotate_right"))
        rotate_right_act.setShortcut("Ctrl+]")
        rotate_right_act.setShortcutContext(Qt.WindowShortcut)
        rotate_right_act.triggered.connect(lambda: self.apply_transform("rotate_right"))

        edit_menu.addAction(tr("action.flip_horizontal")).triggered.connect(
            lambda: self.apply_transform("flip_horizontal")
        )
        edit_menu.addAction(tr("action.flip_vertical")).triggered.connect(
            lambda: self.apply_transform("flip_vertical")
        )

    def _setup_view_menu(self, bar):
        view_menu = bar.addMenu(tr("menu.view"))
        theme_group = QActionGroup(self)
        themes = (
            ("Auto", tr("theme.auto")),
            ("Light", tr("theme.light")),
            ("Dark", tr("theme.dark")),
        )
        for mode, label in themes:
            act = view_menu.addAction(label)
            act.setCheckable(True)
            theme_group.addAction(act)
            if mode == self.current_theme_mode:
                act.setChecked(True)
            act.triggered.connect(lambda _, mode=mode: self.change_theme(mode))

    def _setup_language_menu(self, bar):
        language_menu = bar.addMenu(tr("menu.language"))
        language_group = QActionGroup(self)
        current_language = self.settings.value("language", "en")
        for code, label in AVAILABLE_LANGUAGES.items():
            act = language_menu.addAction(label)
            act.setCheckable(True)
            language_group.addAction(act)
            if code == current_language:
                act.setChecked(True)
            act.triggered.connect(lambda _, code=code: self.change_language(code))

    def _setup_help_menu(self, bar):
        help_menu = bar.addMenu(tr("menu.help"))
        reset_act = help_menu.addAction(tr("action.reset_settings"))
        reset_act.triggered.connect(lambda: AppSettings.reset_all(self))

    def change_language(self, language):
        set_language(language)
        self.settings.setValue("language", language)
        self.sidebar.retranslate_ui()
        if self.original_image:
            self.sidebar.status_label.setText(tr("status.file", name=self.file_list[self.current_index]))
            self.viewer.setText("")
        else:
            self.viewer.setText(tr("label.load_image"))
        self.setup_menu()

    def change_theme(self, mode):
        self.current_theme_mode = mode
        AppSettings.apply_theme(self, mode)
    
    def open_folder(self, path=None):
        if not path:
            path = QFileDialog.getExistingDirectory(self, tr("folder.open_dialog"))
        if path:
            self.folder_path = path
            QSettings("PhotoLab", "ModularPro").setValue("last_folder", path)
            exts = ('.jpg', '.jpeg', '.png', '.webp')
            self.file_list = natsorted([f for f in os.listdir(path) if f.lower().endswith(exts)])
            if self.file_list:
                self.current_index = 0
                self.load_image()

    def load_image(self, reset_history=True):
        if reset_history:
            file_path = os.path.join(self.folder_path, self.file_list[self.current_index])
            self.original_image = Image.open(file_path)
            self.history = [self.original_image.copy()]
            self.redo_stack = []
        
        self.preview_base = self.original_image.copy()
        if self.preview_base.width > 1200:
            self.preview_base.thumbnail((1200, 1200), Image.LANCZOS)
            
        self.sidebar.status_label.setText(tr("status.file", name=self.file_list[self.current_index]))
        self.set_sidebar_actions_enabled(True)
        self.update_image()

    def update_image(self):
        if not self.original_image:
            return
        
        b = self.sidebar.bright_slider.value() / 100.0
        s = self.sidebar.sat_slider.value() / 100.0
        c = self.sidebar.contrast_slider.value() / 100.0
        sh = self.sidebar.sharp_slider.value() / 100.0
        
        blur_val = self.sidebar.blur_slider.value()
        sepia_on = self.sidebar.cb_sepia.isChecked()
        invert_on = self.sidebar.cb_invert.isChecked()
        motion_on = self.sidebar.cb_motion.isChecked()
        
        self.processed_image = ImageProcessor.apply_adjustments(
            self.original_image,
            brightness=b, saturation=s, contrast=c, sharpness=sh,
            blur=blur_val, sepia=sepia_on, invert=invert_on, motion_blur=motion_on
        )
        self.show_image()
        self.status_bar.showMessage(tr("status.resolution", width=self.original_image.width, height=self.original_image.height))

    def show_image(self, image=None):
        # Use the explicitly provided image, or fall back to the processed image
        display_img = image if image is not None else self.processed_image
        
        if not display_img: 
            return

        # Preserve the existing RGB conversion logic
        img = display_img.convert("RGB")
        qimg = QImage(img.tobytes(), img.width, img.height, img.width*3, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)
        
        # Preserve the existing aspect-ratio scaling logic
        self.viewer.setPixmap(pixmap.scaled(
            self.viewer.size(), 
            Qt.KeepAspectRatio, 
            Qt.SmoothTransformation
        ))

    def undo(self):
        if len(self.history) > 1:
            self.redo_stack.append(self.history.pop())
            self.original_image = self.history[-1].copy()
            self.load_image(reset_history=False)

    def redo(self):
        if self.redo_stack:
            img = self.redo_stack.pop()
            self.history.append(img)
            self.original_image = img.copy()
            self.load_image(reset_history=False)

    def apply_crop(self):
        if not self.original_image:
            return

        coords = self.viewer.get_actual_crop_rect(self.original_image)
        if not coords:
            return

        # Preserve the crop operation in undo history before changing the image.
        self.history.append(self.original_image.copy())
        self.redo_stack.clear()

        cropped = self.original_image.crop(coords)
        self.original_image = cropped

        self.preview_base = self.original_image.copy()
        if self.preview_base.width > 1200:
            self.preview_base.thumbnail((1200, 1200), Image.LANCZOS)

        # Slider values and checkboxes intentionally remain unchanged.
        self.update_image()
        self.viewer.rubberBand.hide()
        self.status_bar.showMessage(
            tr("status.cropped", width=self.original_image.width, height=self.original_image.height)
        )

    def auto_enhance_action(self):
        if not self.original_image:
            return
        
        self.history.append(self.original_image.copy())
        self.redo_stack = []
        enhanced = ImageProcessor.apply_auto_enhance(self.original_image)
        if enhanced:
            self.original_image = enhanced
            self.preview_base = self.original_image.copy()
            if self.preview_base.width > 1200:
                self.preview_base.thumbnail((1200, 1200), Image.LANCZOS)
            self.update_image()
            self.status_bar.showMessage(tr("status.auto_enhanced"), 3000)

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Right: self.navigate(1)
        elif e.key() == Qt.Key_Left: self.navigate(-1)
        elif e.key() in (Qt.Key_Return, Qt.Key_Enter): self.apply_crop()

    def navigate(self, direction):
        if not self.file_list: return
        new_index = self.current_index + direction
        if 0 <= new_index < len(self.file_list):
            self.current_index = new_index
            self.load_image()
            self.setFocus()

    def apply_transform(self, operation):
        if not self.original_image:
            return

        self.history.append(self.original_image.copy())
        self.redo_stack.clear()

        if operation == "rotate_left":
            transformed = ImageProcessor.rotate(self.original_image, -90)
        elif operation == "rotate_right":
            transformed = ImageProcessor.rotate(self.original_image, 90)
        elif operation == "flip_horizontal":
            transformed = ImageProcessor.flip(self.original_image, horizontal=True)
        elif operation == "flip_vertical":
            transformed = ImageProcessor.flip(self.original_image, vertical=True)
        else:
            self.history.pop()
            return

        self.original_image = transformed
        self.preview_base = transformed.copy()
        if self.preview_base.width > 1200:
            self.preview_base.thumbnail((1200, 1200), Image.LANCZOS)
        self.update_image()

    def set_sidebar_actions_enabled(self, enabled):
        self.sidebar.set_transform_actions_enabled(enabled)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PhotoLab()
    window.show()
    sys.exit(app.exec())
