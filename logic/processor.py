import io
import os
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


class ImageProcessor:
    @staticmethod
    def apply_adjustments(img, brightness=1.0, saturation=1.0, contrast=1.0, sharpness=1.0, 
                          blur=0, sepia=False, invert=False, motion_blur=False):
        if not img: return None
        res = img.convert("RGB")
        
        # Filtry wykonujemy TYLKO jeśli wartość jest inna niż domyślna
        if brightness != 1.0: res = ImageEnhance.Brightness(res).enhance(brightness)
        if saturation != 1.0: res = ImageEnhance.Color(res).enhance(saturation)
        if contrast != 1.0: res = ImageEnhance.Contrast(res).enhance(contrast)
        
        if invert: res = ImageOps.invert(res)
        if sepia: res = ImageOps.colorize(ImageOps.grayscale(res), "#704214", "#C0A080") # Błyskawiczna sepia
        
        # Blur na końcu i tylko jeśli > 0
        if blur > 0: res = res.filter(ImageFilter.GaussianBlur(radius=blur))
        if motion_blur: res = res.filter(ImageFilter.BoxBlur(radius=3)) 
        
        if sharpness != 1.0: res = ImageEnhance.Sharpness(res).enhance(sharpness)
        return res

    @staticmethod
    def _apply_sepia(img):
        """Metoda pomocnicza do nakładania filtru sepii."""
        width, height = img.size
        pixels = img.load()
        for py in range(height):
            for px in range(width):
                r, g, b = pixels[px, py]
                # Standardowa macierz sepii
                tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                pixels[px, py] = (min(tr, 255), min(tg, 255), min(tb, 255))
        return img

    @staticmethod
    def apply_auto_enhance(img):
        if not img: return None
        # Konwertujemy do RGB, aby autocontrast działał poprawnie
        res = img.convert("RGB")
        # cutoff=1 odcina 1% skrajnych pikseli (szumów), co daje naturalniejszy efekt
        res = ImageOps.autocontrast(res, cutoff=1)
        return res

    @staticmethod
    def prepare_for_web(img, width=1920, sharpen=True, watermark_path=None):
        if not img: return None
        res = img.copy()
        
        # 1. Skalowanie
        if width > 0 and res.width > width:
            ratio = width / float(res.width)
            new_h = int(res.height * ratio)
            res = res.resize((width, new_h), Image.LANCZOS)
            
            # 2. Inteligentne ostrzenie po skalowaniu (Unsharp Mask)
            if sharpen:
                res = res.filter(ImageFilter.UnsharpMask(radius=1, percent=45, threshold=3))
        
        # 3. Znak wodny
        if watermark_path and os.path.exists(watermark_path):
            try:
                logo = Image.open(watermark_path).convert("RGBA")
                # Dynamiczna szerokość logo: 15% obrazu wyjściowego
                wm_w = int(res.width * 0.15)
                wm_h = int(logo.height * (wm_w / logo.width))
                logo = logo.resize((wm_w, wm_h), Image.LANCZOS)
                
                # Pozycja: prawy dolny róg (20px marginesu)
                pos = (res.width - wm_w - 20, res.height - wm_h - 20)
                
                if res.mode != "RGBA":
                    res = res.convert("RGBA")
                
                # Nakładanie logo z uwzględnieniem przezroczystości (maska logo)
                res.paste(logo, pos, logo)
                res = res.convert("RGB")
            except Exception as e:
                print(f"Błąd znaku wodnego: {e}")
                
        return res

    @staticmethod
    def get_size_estimate(img, width=1920, quality=85, fmt="WEBP"):
        if not img: return 0
        buffer = io.BytesIO()
        try:
            temp = img.copy()
            # Skalowanie do estymacji, aby wynik był zbliżony do realnego eksportu
            if width > 0 and temp.width > width:
                ratio = width / float(temp.width)
                temp = temp.resize((width, int(temp.height * ratio)), Image.LANCZOS)
            
            # Konwersja formatu dla Pillow
            save_fmt = "JPEG" if fmt.upper() == "JPG" else fmt.upper()
            
            # Optymalizacja dla WebP/JPEG
            temp.save(buffer, format=save_fmt, quality=quality, optimize=True)
            return buffer.tell() / 1024 # Wynik w KB
        except Exception as e:
            print(f"Błąd estymacji: {e}")
            return 0