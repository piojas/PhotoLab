import unittest

from PIL import Image

from logic.processor import ImageProcessor


class ImageProcessorTransformTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", (2, 3), (100, 120, 140))

    def test_rotate_clockwise(self):
        result = ImageProcessor.rotate(self.image, 90)
        self.assertEqual(result.size, (3, 2))

    def test_rotate_counterclockwise(self):
        result = ImageProcessor.rotate(self.image, -90)
        self.assertEqual(result.size, (3, 2))

    def test_flip_horizontal(self):
        result = ImageProcessor.flip(self.image, horizontal=True)
        self.assertEqual(result.getpixel((0, 0)), self.image.getpixel((1, 0)))

    def test_flip_vertical(self):
        result = ImageProcessor.flip(self.image, vertical=True)
        self.assertEqual(result.getpixel((0, 0)), self.image.getpixel((0, 2)))

    def test_rotate_rejects_other_angles(self):
        with self.assertRaises(ValueError):
            ImageProcessor.rotate(self.image, 180)


class ImageProcessorAdjustmentTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.new("RGB", (32, 24), (100, 120, 140))

    def test_adjustments_do_not_mutate_source_image(self):
        source_copy = self.image.copy()
        result = ImageProcessor.apply_adjustments(
            self.image,
            brightness=1.5,
            saturation=0.5,
            contrast=1.2,
            sharpness=1.1,
            blur=1,
            sepia=True,
            invert=False,
            motion_blur=False,
        )
        self.assertEqual(result.size, self.image.size)
        self.assertEqual(self.image.tobytes(), source_copy.tobytes())

    def test_none_image_has_no_adjustments(self):
        self.assertIsNone(ImageProcessor.apply_adjustments(None))

    def test_size_estimate_is_positive_for_supported_format(self):
        estimate = ImageProcessor.get_size_estimate(
            self.image,
            width=16,
            quality=85,
            fmt="WEBP",
        )
        self.assertGreater(estimate, 0)

    def test_cropped_image_keeps_adjustment_state(self):
        cropped = self.image.crop((0, 0, 16, 12))
        result = ImageProcessor.apply_adjustments(
            cropped,
            brightness=1.5,
            saturation=0.7,
            contrast=1.2,
            sharpness=1.1,
            blur=0,
            sepia=False,
            invert=False,
            motion_blur=False,
        )
        self.assertEqual(result.size, (16, 12))
        self.assertNotEqual(result.tobytes(), cropped.tobytes())


if __name__ == "__main__":
    unittest.main()
