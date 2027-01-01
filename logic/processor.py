import io
import os
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


class ImageProcessor:
    @staticmethod
    def apply_adjustments(img, brightness=1.0, saturation=1.0, contrast=1.0, sharpness=1.0, 
                          blur=0, sepia=False, invert=False, motion_blur=False):
        if not img: return None
        res = img.convert("RGB")
        
        # Apply filters only when their value differs from the default.
        if brightness != 1.0: res = ImageEnhance.Brightness(res).enhance(brightness)
        if saturation != 1.0: res = ImageEnhance.Color(res).enhance(saturation)
        if contrast != 1.0: res = ImageEnhance.Contrast(res).enhance(contrast)
        
        if invert: res = ImageOps.invert(res)
        if sepia: res = ImageOps.colorize(ImageOps.grayscale(res), "#704214", "#C0A080") # Fast sepia effect
        
        # Apply blur last and only when it is greater than zero.
        if blur > 0: res = res.filter(ImageFilter.GaussianBlur(radius=blur))
        if motion_blur: res = res.filter(ImageFilter.BoxBlur(radius=3)) 
        
        if sharpness != 1.0: res = ImageEnhance.Sharpness(res).enhance(sharpness)
        return res

    @staticmethod
    def _apply_sepia(img):
        """Apply the sepia filter using a standard color matrix."""
        width, height = img.size
        pixels = img.load()
        for py in range(height):
            for px in range(width):
                r, g, b = pixels[px, py]
                # Standard sepia matrix
                tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                pixels[px, py] = (min(tr, 255), min(tg, 255), min(tb, 255))
        return img

    @staticmethod
    def apply_auto_enhance(img):
        if not img: return None
        # Convert to RGB before applying autocontrast.
        res = img.convert("RGB")
        # A cutoff of 1 trims 1% of the extremes for a more natural result.
        res = ImageOps.autocontrast(res, cutoff=1)
        return res

    @staticmethod
    def prepare_for_web(img, width=1920, sharpen=True, watermark_path=None):
        if not img: return None
        res = img.copy()
        
        # 1. Scaling
        if width > 0 and res.width > width:
            ratio = width / float(res.width)
            new_h = int(res.height * ratio)
            res = res.resize((width, new_h), Image.LANCZOS)
            
            # 2. Intelligent sharpening after scaling (Unsharp Mask)
            if sharpen:
                res = res.filter(ImageFilter.UnsharpMask(radius=1, percent=45, threshold=3))
        
        # 3. Watermark
        if watermark_path and os.path.exists(watermark_path):
            try:
                logo = Image.open(watermark_path).convert("RGBA")
                # Scale the logo dynamically to 15% of the output image width.
                wm_w = int(res.width * 0.15)
                wm_h = int(logo.height * (wm_w / logo.width))
                logo = logo.resize((wm_w, wm_h), Image.LANCZOS)
                
                # Position in the bottom-right corner with a 20px margin.
                pos = (res.width - wm_w - 20, res.height - wm_h - 20)
                
                if res.mode != "RGBA":
                    res = res.convert("RGBA")
                
                # Apply the logo with its transparency mask.
                res.paste(logo, pos, logo)
                res = res.convert("RGB")
            except Exception as e:
                print(f"Watermark processing error: {e}")
                
        return res

    @staticmethod
    def get_size_estimate(img, width=1920, quality=85, fmt="WEBP"):
        if not img: return 0
        buffer = io.BytesIO()
        try:
            temp = img.copy()
            # Scale the copy for the size estimate.
            if width > 0 and temp.width > width:
                ratio = width / float(temp.width)
                temp = temp.resize((width, int(temp.height * ratio)), Image.LANCZOS)
            
            # Pillow format conversion
            save_fmt = "JPEG" if fmt.upper() == "JPG" else fmt.upper()
            
            # WebP/JPEG optimization
            temp.save(buffer, format=save_fmt, quality=quality, optimize=True)
            return buffer.tell() / 1024 # Result in KB
        except Exception as e:
            print(f"Size estimate error: {e}")
            return 0

    @staticmethod
    def rotate(img, degrees):
        if not img:
            return None

        if degrees == 90:
            return img.transpose(Image.Transpose.ROTATE_270)
        if degrees == -90:
            return img.transpose(Image.Transpose.ROTATE_90)
        raise ValueError("Only 90-degree and -90-degree rotations are supported")

    @staticmethod
    def flip(img, horizontal=False, vertical=False):
        if not img:
            return None

        result = img.copy()
        if horizontal:
            result = result.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if vertical:
            result = result.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        return result