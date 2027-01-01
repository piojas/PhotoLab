from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QMessageBox
from logic.styles import get_theme
from logic.i18n import tr


class AppSettings:
    @staticmethod
    def apply_theme(parent, mode):
        # Consistent application name
        settings = QSettings("PhotoLab", "ModularPro")
        parent.current_theme_mode = mode
        
        # Persist the choice so it is remembered after restart
        settings.setValue("theme_mode", mode)
        
        # get_theme handles system-mode detection for "Auto"
        new_style = get_theme(mode)

        app = QApplication.instance()
        # Clear the old stylesheet, then apply the new one
        app.setStyleSheet(new_style)

        # Force all widgets to refresh
        for widget in app.allWidgets():
            widget.style().unpolish(widget)
            widget.style().polish(widget)
            widget.update()

        # Restored CropLabel frame correction
        if hasattr(parent, 'viewer'):
            # Determine whether the theme is light from CSS colors
            is_light = "#f8f9fa" in new_style.lower() or "#ffffff" in new_style.lower()
            
            # Use a blue frame on light themes for better contrast
            # Use a white frame on dark themes for better contrast
            if is_light:
                rb_style = "border: 2px solid #3498db; background: rgba(52, 152, 219, 40);"
            else:
                rb_style = "border: 2px solid #ffffff; background: rgba(255, 255, 255, 30);"
            
            # Apply the style directly to the viewer rubber band
            if hasattr(parent.viewer, 'rubberBand'):
                parent.viewer.rubberBand.setStyleSheet(rb_style)

    @staticmethod
    def reset_all(parent):
        reply = QMessageBox.question(
            parent,
            tr("reset.title"),
            tr("reset.message"),
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            QSettings("PhotoLab", "ModularPro").clear()
            QApplication.quit()