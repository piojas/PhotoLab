# PhotoLab 📸

PhotoLab is a lightweight, modular desktop application for batch image processing and quick photo editing. Built with **Python 3**, **PySide6** (Qt for Python), and the **Pillow** library, it offers a seamless experience for common photographic adjustments with a modern, adaptive interface.

---

## ✨ Features

- **Real-time Image Adjustments**: Fine-tune Brightness, Saturation, Contrast, and Sharpness with instant feedback.
- **Special Effects**: Apply Sepia, Inversion (Negative), Blur, and Motion Blur effects.
- **Precision Cropping**: Interactive UI for selecting and cropping image areas with automatic coordinate mapping from screen to source.
- **Adaptive UI**: Modern interface supporting Dark, Light, and System-synced modes (powered by `darkdetect`).
- **Non-Destructive Workflow**: Full undo/redo support for all operations.
- **Auto-Enhance**: One-click intelligence for color and contrast correction.
- **Batch Ready**: Designed for fast navigation through image folders.
- **Supported Formats**: Full support for **JPG, PNG, WebP, BMP**, and **TIFF**.

---

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **GUI Framework:** PySide6 (Qt 6)
- **Image Processing:** Pillow (PIL)
- **Theme Detection:** darkdetect
- **Natural Sorting:** natsort

---

## 📂 Project Structure

```
batchImages/
├── main.py                  # Entry point & Main Window logic
├── requirements.txt         # Project dependencies
├── logic/
│   ├── processor.py         # Pillow-based manipulation logic
│   ├── settings_manager.py # QSettings & Theme management
│   ├── styles.py            # Dynamic QSS (Qt Stylesheets)
│   └── actions.py           # Export actions (single & batch)
├── widgets/
│   ├── sidebar.py           # Control panel (Sliders/Buttons)
│   ├── viewer.py            # Custom Widget for Image Display & Cropping
│   ├── export_dialog.py    # Export dialog
│   └── menu_bar.py          # Menu bar
```

---

## 🚀 Getting Started

### Prerequisites

Make sure you have Python 3.x installed.

### Installation

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install PySide6 Pillow darkdetect natsort
```

### Running the Application

```bash
python main.py
```

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Ctrl + O** | Open Folder |
| **Ctrl + Z** | Undo Action |
| **Ctrl + Y** | Redo Action |
| **Return (Enter)** | Apply Crop Selection |
| **Ctrl + S** | Save Current Image |
| **Ctrl + E** | Export Single Image |
| **Ctrl + B** | Batch Export |
| **Right Arrow** | Next Image |
| **Left Arrow** | Previous Image |

---

## 🎨 UI Customization

The application automatically saves your preferences. You can switch themes via the **View** menu:

- **Dark Mode**: High-contrast, easy on the eyes.
- **Light Mode**: Clean, classic look.
- **Auto**: Synchronizes with your OS system settings.

---

## 📝 License

The project is available under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## 👤 Author

PhotoLab - ModularPro Edition by **yas4kipi**