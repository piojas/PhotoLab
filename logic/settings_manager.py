from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QMessageBox
from logic.styles import get_theme


class AppSettings:
    @staticmethod
    def apply_theme(parent, mode):
        # Spójna nazwa aplikacji
        settings = QSettings("PhotoLab", "ModularPro")
        parent.current_theme_mode = mode
        
        # Zapisujemy, żeby po restarcie było pamiętane
        settings.setValue("theme_mode", mode)
        
        # Pobieramy styl (get_theme zajmuje się wykrywaniem systemowym trybu dla "Auto")
        new_style = get_theme(mode)

        app = QApplication.instance()
        # Najpierw czyścimy, potem nakładamy nowy styl
        app.setStyleSheet(new_style)

        # Wymuszamy odświeżenie wszystkich widżetów
        for widget in app.allWidgets():
            widget.style().unpolish(widget)
            widget.style().polish(widget)
            widget.update()

        # --- PRZYWRÓCONA POPRAWKA RAMKI CropLabel ---
        if hasattr(parent, 'viewer'):
            # Sprawdzamy czy motyw jest jasny na podstawie kolorów w CSS
            is_light = "#f8f9fa" in new_style.lower() or "#ffffff" in new_style.lower()
            
            # Jeśli jasny: niebieska ramka (lepiej widoczna na białym)
            # Jeśli ciemny: biała ramka (lepiej widoczna na czarnym)
            if is_light:
                rb_style = "border: 2px solid #3498db; background: rgba(52, 152, 219, 40);"
            else:
                rb_style = "border: 2px solid #ffffff; background: rgba(255, 255, 255, 30);"
            
            # Aplikujemy styl bezpośrednio do rubberBand w viewerze
            if hasattr(parent.viewer, 'rubberBand'):
                parent.viewer.rubberBand.setStyleSheet(rb_style)

    @staticmethod
    def reset_all(parent):
        reply = QMessageBox.question(
            parent, "Reset", 
            "Wyczyścić wszystkie ustawienia i zamknąć program?", 
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            QSettings("PhotoLab", "ModularPro").clear()
            QApplication.quit()