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

class PhotoLab(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PhotoLab")
        self.resize(1200, 800)

        # 1. Ujednolicone QSettings
        self.settings = QSettings("PhotoLab", "ModularPro")
        
        # 2. Wczytujemy tryb ZANIM zbudujemy UI (init_ui)
        self.current_theme_mode = self.settings.value("theme_mode", "Ciemny")

        self.original_image = None
        self.processed_image = None
        self.file_list, self.current_index = [], -1
        self.folder_path = ""
        self.history, self.redo_stack = [], []

        # 3. Teraz budujemy UI - pętla w menu zobaczy poprawny current_theme_mode
        self.init_ui()

        # 4. Aplikujemy styl fizycznie
        AppSettings.apply_theme(self, self.current_theme_mode)
        
        # 5. Przywracanie folderu
        last_folder = self.settings.value("last_folder")
        if last_folder and os.path.exists(last_folder):
            QTimer.singleShot(100, lambda: self.open_folder(last_folder))

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        self.main_layout = QHBoxLayout(central)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 1. Inicjalizacja komponentów
        self.sidebar = Sidebar()
        self.viewer = CropLabel("Wczytaj zdjęcie (Ctrl+O)", self)
        self.viewer.setMouseTracking(True)
        
        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.viewer, 1)

        # 2. Ustawienie Focus Policy (Naprawa nawigacji strzałkami)
        # Dzięki temu kliknięcie w suwak lub przycisk nie zabiera fokusu z okna głównego
        interactive_widgets = [
            self.sidebar.bright_slider, self.sidebar.sat_slider, 
            self.sidebar.contrast_slider, self.sidebar.sharp_slider,
            self.sidebar.blur_slider, self.sidebar.cb_sepia,
            self.sidebar.cb_invert, self.sidebar.cb_motion,
            self.sidebar.btn_auto_enhance, self.sidebar.btn_reset
        ]
        
        for widget in interactive_widgets:
            widget.setFocusPolicy(Qt.NoFocus)

        # 3. Podłączenie sygnałów (Korekty i Filtry)
        # Używamy sliderReleased, aby nie przymulać podglądu przy przsuwaniu
        sliders = [
            self.sidebar.bright_slider, self.sidebar.sat_slider, 
            self.sidebar.contrast_slider, self.sidebar.sharp_slider,
            self.sidebar.blur_slider
        ]
        for s in sliders:
            s.sliderReleased.connect(self.update_image)

        # 4. Podłączenie checkboxów i przycisków
        self.sidebar.cb_sepia.stateChanged.connect(self.update_image)
        self.sidebar.cb_invert.stateChanged.connect(self.update_image)
        self.sidebar.cb_motion.stateChanged.connect(self.update_image)
        
        self.sidebar.btn_auto_enhance.clicked.connect(self.auto_enhance_action)
        self.sidebar.btn_reset.clicked.connect(self.reset_sliders)
        
        # 5. UI Systemowe
        self.setup_menu()
        self.status_bar = self.statusBar()
        
        # Upewnienie się, że okno główne może przyjmować fokus
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()

    def reset_sliders(self):
        # Blokujemy sygnały, żeby nie odświeżać obrazu 8 razy z rzędu
        sliders = [self.sidebar.bright_slider, self.sidebar.sat_slider, 
                   self.sidebar.contrast_slider, self.sidebar.sharp_slider,
                   self.sidebar.blur_slider]
        
        for s in sliders:
            s.blockSignals(True)
            # Ustawiamy domyślne (100 dla korekt, 0 dla blura)
            s.setValue(100 if s != self.sidebar.blur_slider else 0)
            s.blockSignals(False)
            
        self.sidebar.cb_sepia.setChecked(False)
        self.sidebar.cb_invert.setChecked(False)
        self.sidebar.cb_motion.setChecked(False)
        
        self.update_image()

    def setup_menu(self):
        bar = self.menuBar()
        
        # --- MENU PLIK ---
        file_menu = bar.addMenu("&Plik")
        
        # Otwórz Folder
        open_act = file_menu.addAction("Otwórz Folder...")
        open_act.setShortcut("Ctrl+O")
        open_act.setShortcutContext(Qt.WindowShortcut)
        open_act.triggered.connect(self.open_folder)
        
        file_menu.addSeparator()

        # Eksport Pojedynczy
        exp_act = file_menu.addAction("Eksportuj zdjęcie...")
        exp_act.setShortcut("Ctrl+E")
        exp_act.setShortcutContext(Qt.WindowShortcut)
        exp_act.triggered.connect(
            lambda: PhotoActions.run_export(self, "Eksport Pojedynczego Zdjęcia")
        )

        # Eksport Masowy
        batch_act = file_menu.addAction("Masowy Eksport (Batch)...")
        batch_act.setShortcut("Ctrl+B")
        batch_act.setShortcutContext(Qt.WindowShortcut)
        batch_act.triggered.connect(
            lambda: PhotoActions.run_batch_export(self, "Masowe Przetwarzanie (Batch)")
        )
        
        file_menu.addSeparator()
        file_menu.addAction("Wyjdź").triggered.connect(self.close)

        # --- MENU EDYCJA ---
        edit_menu = bar.addMenu("&Edycja")
        
        undo_act = edit_menu.addAction("Cofnij")
        undo_act.setShortcut("Ctrl+Z")
        undo_act.setShortcutContext(Qt.WindowShortcut)
        undo_act.triggered.connect(self.undo)
        
        redo_act = edit_menu.addAction("Ponów")
        redo_act.setShortcut("Ctrl+Shift+Z")
        redo_act.setShortcutContext(Qt.WindowShortcut)
        redo_act.triggered.connect(self.redo)
        
        edit_menu.addSeparator()
        
        crop_act = edit_menu.addAction("Przytnij zaznaczenie")
        crop_act.setShortcut("Return") 
        crop_act.setShortcutContext(Qt.WindowShortcut)
        crop_act.triggered.connect(self.apply_crop)

        # --- MENU WIDOK ---
        view_menu = bar.addMenu("&Widok")
        theme_group = QActionGroup(self)
        for m in ["Auto", "Jasny", "Ciemny"]:
            act = view_menu.addAction(m)
            act.setCheckable(True)
            theme_group.addAction(act)
            # Ustawienie zaznaczenia na starcie (domyślnie Auto lub Ciemny)
            if m == self.current_theme_mode: 
                act.setChecked(True)
            act.triggered.connect(lambda _, mode=m: self.change_theme(mode))

        # --- MENU POMOC ---
        help_menu = bar.addMenu("&Pomoc")
        reset_act = help_menu.addAction("Resetuj ustawienia aplikacji")
        reset_act.triggered.connect(lambda: AppSettings.reset_all(self))

    def change_theme(self, mode):
        self.current_theme_mode = mode # Aktualizujemy stan w oknie
        AppSettings.apply_theme(self, mode) # Aplikujemy i zapisujemy do QSettings
    
    def open_folder(self, path=None):
        if not path: path = QFileDialog.getExistingDirectory(self, "Folder")
        if path:
            self.folder_path = path
            QSettings("GhostLab", "PhotoEditor").setValue("last_folder", path)
            exts = ('.jpg', '.jpeg', '.png', '.webp')
            self.file_list = natsorted([f for f in os.listdir(path) if f.lower().endswith(exts)])
            if self.file_list: 
                self.current_index = 0
                self.load_image()

    def load_image(self):
        file_path = os.path.join(self.folder_path, self.file_list[self.current_index])
        self.original_image = Image.open(file_path)
        self.history = [self.original_image.copy()]
        self.redo_stack = []
        
        self.preview_base = self.original_image.copy()
        if self.preview_base.width > 1200:
            self.preview_base.thumbnail((1200, 1200), Image.LANCZOS)
            
        self.sidebar.status_label.setText(f"Plik: {self.file_list[self.current_index]}")
        self.update_image()

    def update_image(self):
        if not self.original_image: return
        
        # Pobieramy wartości z sidebaru
        b = self.sidebar.bright_slider.value() / 100.0
        s = self.sidebar.sat_slider.value() / 100.0
        c = self.sidebar.contrast_slider.value() / 100.0
        sh = self.sidebar.sharp_slider.value() / 100.0
        
        blur_val = self.sidebar.blur_slider.value()
        sepia_on = self.sidebar.cb_sepia.isChecked()
        invert_on = self.sidebar.cb_invert.isChecked()
        motion_on = self.sidebar.cb_motion.isChecked()
        
        # ZMIANA: Używamy self.original_image jako bazy
        self.processed_image = ImageProcessor.apply_adjustments(
            self.original_image, # <--- TUTAJ BYŁ BŁĄD
            brightness=b, saturation=s, contrast=c, sharpness=sh,
            blur=blur_val, sepia=sepia_on, invert=invert_on, motion_blur=motion_on
        )
        self.show_image()
        self.status_bar.showMessage(f"Rozdzielczość: {self.original_image.width}x{self.original_image.height}")      

    def show_image(self, image=None):
        # Jeśli podano obraz (np. po kadrowaniu), użyj go. 
        # W przeciwnym razie użyj self.processed_image.
        display_img = image if image is not None else self.processed_image
        
        if not display_img: 
            return

        # Twoja oryginalna logika konwersji (bez zmian)
        img = display_img.convert("RGB")
        qimg = QImage(img.tobytes(), img.width, img.height, img.width*3, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)
        
        # Twoje skalowanie (bez zmian)
        self.viewer.setPixmap(pixmap.scaled(
            self.viewer.size(), 
            Qt.KeepAspectRatio, 
            Qt.SmoothTransformation
        ))

    def undo(self):
        if len(self.history) > 1:
            self.redo_stack.append(self.history.pop())
            self.original_image = self.history[-1].copy()
            self.load_image() # Uproszczone odświeżanie

    def redo(self):
        if self.redo_stack:
            img = self.redo_stack.pop()
            self.history.append(img)
            self.original_image = img.copy()
            self.load_image()

    def apply_crop(self):
        if not self.original_image: 
            return
        
        # 1. Pobieramy współrzędne (przeliczone na realne piksele)
        coords = self.viewer.get_actual_crop_rect(self.original_image)
        
        if coords:
            # 2. WYCINANIE - Nadpisujemy oryginał (to jest kluczowe!)
            self.original_image = self.original_image.crop(coords)
            
            # 3. SYNCHRONIZACJA - Aktualizujemy bazę podglądu i obraz roboczy
            # Dzięki temu suwaki będą teraz operować na nowym wymiarze zdjęcia
            self.preview_base = self.original_image.copy()
            self.processed_image = self.original_image.copy()
            
            # 4. RESET INTERFEJSU - Suwaki wracają do 100%, bo mamy "nowe" zdjęcie
            if hasattr(self.sidebar, 'reset_sliders_silent'):
                self.sidebar.reset_sliders_silent()
            
            # 5. HISTORIA - Dodajemy do cofania (Ctrl+Z)
            self.history.append(self.original_image.copy())
            self.redo_stack.clear()
            
            # 6. ODŚWIEŻENIE - Pokazujemy wykadrowany obraz i chowamy ramkę
            self.show_image()
            self.viewer.rubberBand.hide()
            
            # Aktualizacja statusu
            self.status_bar.showMessage(f"Wykadrowano: {self.original_image.width}x{self.original_image.height}")

    def auto_enhance_action(self):
        if not self.original_image: return
        
        # 1. Zapisujemy stan do historii (Undo)
        self.history.append(self.original_image.copy())
        self.redo_stack = []
        
        # 2. Aplikujemy auto-korektę na oryginale
        enhanced = ImageProcessor.apply_auto_enhance(self.original_image)
        if enhanced:
            self.original_image = enhanced
            
            # 3. Aktualizujemy bazę podglądu (preview_base)
            self.preview_base = self.original_image.copy()
            if self.preview_base.width > 1200:
                self.preview_base.thumbnail((1200, 1200), Image.LANCZOS)
            
            # 4. Odświeżamy obraz (z zachowaniem ustawień suwaków)
            self.update_image()
            self.status_bar.showMessage("Zastosowano automatyczne ulepszanie", 3000)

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

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PhotoLab()
    window.show()
    sys.exit(app.exec())