import darkdetect

def get_menu_style(bg, text, border, selected_bg):
    return f"""
    QMenuBar {{ background-color: {bg}; color: {text}; border-bottom: 1px solid {border}; }}
    QMenuBar::item {{ padding: 4px 10px; background: transparent; }}
    QMenuBar::item:selected {{ background-color: {selected_bg}; color: white; }}
    QMenu {{ background-color: {bg}; color: {text}; border: 1px solid {border}; padding: 0px; border-radius: 0px; }}
    QMenu::item {{ padding: 4px 25px; }}
    QMenu::item:selected {{ background-color: {selected_bg}; color: white; }}
    QMenu::separator {{ height: 1px; background: {border}; margin: 4px 10px; }}
    """

def get_button_style(bg, text, border, hover):
    return f"""
    QPushButton#ActionBtn {{
        background-color: {bg}; 
        color: {text}; 
        border: 1px solid {border};
        padding: 6px; 
        border-radius: 0px; 
    }}
    QPushButton#ActionBtn:hover {{ 
        background-color: {hover}; 
        border: 1px solid #3498db; 
    }}
    """

def get_crop_frame_style(is_light):
    if is_light:
        return "border: 2px solid #3498db; background: rgba(52, 152, 219, 40);"
    return "border: 2px solid #ffffff; background: rgba(255, 255, 255, 30);"


def get_export_preview_style():
    return """
        QLabel {
            color: #2ecc71;
            font-size: 15px;
            background: rgba(46, 204, 113, 0.1);
            border-radius: 5px;
            padding: 12px;
            border: 1px solid rgba(46, 204, 113, 0.3);
        }
    """


LIGHT_THEME = f"""
    QMainWindow, QWidget {{ background-color: #f8f9fa; color: #212529; }}
    QFrame#Sidebar {{ background-color: #ffffff; border-right: 1px solid #dee2e6; }}
    QSlider::groove:horizontal {{ border: 1px solid #ced4da; height: 4px; background: #e9ecef; }}
    QSlider::handle:horizontal {{ background: #3498db; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; }}
    {get_menu_style("#ffffff", "#212529", "#dee2e6", "#0078d4")}
    {get_button_style("#e9ecef", "#212529", "#ced4da", "#dee2e6")}
"""

DARK_THEME = f"""
    QMainWindow, QWidget {{ background-color: #1e1e1e; color: #e0e0e0; }}
    QFrame#Sidebar {{ background-color: #252526; border-right: 1px solid #333333; }}
    QSlider::groove:horizontal {{ background: #333333; height: 4px; }}
    QSlider::handle:horizontal {{ background: #555555; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; }}
    {get_menu_style("#2b2b2b", "#ffffff", "#555555", "#0078d4")}
    {get_button_style("#3d3d3d", "#ffffff", "#555555", "#4d4d4d")}
"""

def get_theme(mode):
    if mode == "Auto":
        sys_mode = darkdetect.theme() # Returns 'Dark', 'Light', or None
        mode = "Dark" if sys_mode != "Light" else "Light"

    return DARK_THEME if mode in ["Dark", "Ciemny"] else LIGHT_THEME