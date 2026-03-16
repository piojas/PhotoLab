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
        sys_mode = darkdetect.theme() # Zwraca 'Dark', 'Light' lub None
        mode = "Ciemny" if sys_mode != "Light" else "Jasny"
    
    return DARK_THEME if mode in ["Ciemny", "Dark"] else LIGHT_THEME