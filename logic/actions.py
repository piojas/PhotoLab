import os, subprocess
from PySide6.QtWidgets import QFileDialog, QProgressDialog, QMessageBox, QApplication
from PySide6.QtCore import QSettings, Qt
from PIL import Image
from logic.processor import ImageProcessor
from logic.i18n import tr
from widgets.export_dialog import ExportDialog

class PhotoActions:
    @staticmethod
    def _get_sidebar_values(parent):
        """Collect all image-processing parameters from the UI."""
        return {
            "brightness": parent.sidebar.bright_slider.value() / 100.0,
            "saturation": parent.sidebar.sat_slider.value() / 100.0,
            "contrast": parent.sidebar.contrast_slider.value() / 100.0,
            "sharpness": parent.sidebar.sharp_slider.value() / 100.0,
            "blur": parent.sidebar.blur_slider.value(),
            "sepia": parent.sidebar.cb_sepia.isChecked(),
            "invert": parent.sidebar.cb_invert.isChecked(),
            "motion_blur": parent.sidebar.cb_motion.isChecked()
        }

    @staticmethod
    def run_export(parent, title=None):
        if not parent.processed_image:
            return
        dialog = ExportDialog(parent, parent.processed_image, title=title or tr("crop_dialog.export_single"))
        if not dialog.exec():
            return
        s = dialog.get_settings()

        qs = QSettings("PhotoLab", "ModularPro")
        for key in ['width', 'quality', 'format']:
            qs.setValue(f"export_{key}", s[key])

        ext = s['format'].lower()
        current_file = parent.file_list[parent.current_index]
        suggested = f"web_{os.path.splitext(current_file)[0]}.{ext}"
        path, _ = QFileDialog.getSaveFileName(parent, tr("dialog.save_as"), suggested, f"Image (*.{ext})")

        if path:
            if not path.lower().endswith(f".{ext}"):
                path += f".{ext}"

            vals = PhotoActions._get_sidebar_values(parent)
            full_proc = ImageProcessor.apply_adjustments(parent.original_image, **vals)
            final = ImageProcessor.prepare_for_web(
                full_proc,
                width=s['width'],
                watermark_path="logo.png" if s['watermark'] else None
            )

            save_fmt = "JPEG" if ext == "jpg" else ext.upper()
            final.save(path, format=save_fmt, quality=s['quality'])
            parent.statusBar().showMessage(tr("dialog.save_success", name=os.path.basename(path)), 5000)

    @staticmethod
    def run_batch_export(parent, title=None):
        if not parent.file_list or not parent.folder_path:
            return

        dialog = ExportDialog(parent, parent.processed_image, title=title or tr("crop_dialog.export_batch"))
        if not dialog.exec():
            return
        s = dialog.get_settings()

        out_dir = os.path.join(parent.folder_path, "Export_WWW")
        if not os.path.exists(out_dir):
            os.makedirs(out_dir)

        vals = PhotoActions._get_sidebar_values(parent)
        progress = QProgressDialog(tr("progress.processing"), tr("progress.cancel"), 0, len(parent.file_list), parent)
        progress.setWindowModality(Qt.WindowModal)

        count = 0
        ext = s['format'].lower()
        save_fmt = "JPEG" if ext == "jpg" else ext.upper()

        for i, filename in enumerate(parent.file_list):
            if progress.wasCanceled():
                break

            try:
                file_path = os.path.join(parent.folder_path, filename)
                with Image.open(file_path) as img:
                    proc = ImageProcessor.apply_adjustments(img, **vals)
                    final = ImageProcessor.prepare_for_web(
                        proc,
                        width=s['width'],
                        watermark_path="logo.png" if s['watermark'] else None
                    )
                    save_name = f"web_{os.path.splitext(filename)[0]}.{ext}"
                    final.save(os.path.join(out_dir, save_name), save_fmt, quality=s['quality'])
                    count += 1
            except Exception as e:
                print(tr("dialog.processing_error", name=filename, error=e))

            progress.setValue(i + 1)
            QApplication.processEvents()

        progress.close()

        try:
            subprocess.run(["xdg-open", out_dir], check=False)
        except Exception:
            pass

        QMessageBox.information(
            parent,
            tr("dialog.export_complete_title"),
            tr("dialog.export_complete", count=count, location=out_dir)
        )