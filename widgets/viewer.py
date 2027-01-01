from PySide6.QtWidgets import QLabel, QRubberBand
from PySide6.QtCore import Qt, QRect, QPoint, QSize
from PySide6.QtGui import QPainter, QPen

class CropLabel(QLabel):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setAlignment(Qt.AlignCenter)
        self.setFocusPolicy(Qt.NoFocus) 
        # RubberBand to ta niebieska ramka systemowa do zaznaczania
        self.rubberBand = QRubberBand(QRubberBand.Rectangle, self)
        self.origin = QPoint()
        self.selection_rect = QRect()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.origin = event.pos()
            self.rubberBand.setGeometry(QRect(self.origin, QSize()))
            self.rubberBand.show()
        elif event.button() == Qt.RightButton:
            # Cancel the selection with a right click
            self.rubberBand.hide()
            self.selection_rect = QRect()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton: # Only while the left button is pressed
            self.selection_rect = QRect(self.origin, event.pos()).normalized()
            self.rubberBand.setGeometry(self.selection_rect)

    def get_actual_crop_rect(self, pil_image):
        if not self.rubberBand.isVisible() or not self.pixmap():
            return None

        rect = self.rubberBand.geometry()
        
        # Size of the scaled pixmap displayed in the widget
        pw = self.pixmap().width()
        ph = self.pixmap().height()
        
        # Margins around the image because the background is centered
        offset_x = (self.width() - pw) / 2
        offset_y = (self.height() - ph) / 2
        
        # Relative coordinates inside the actual image
        # Remove the offset so (0, 0) is the image corner, not the widget corner
        rx1 = (rect.left() - offset_x) / pw
        ry1 = (rect.top() - offset_y) / ph
        rx2 = (rect.right() - offset_x) / pw
        ry2 = (rect.bottom() - offset_y) / ph
        
        # Convert to original image pixels
        x1 = int(rx1 * pil_image.width)
        y1 = int(ry1 * pil_image.height)
        x2 = int(rx2 * pil_image.width)
        y2 = int(ry2 * pil_image.height)
        
        # Clamp the rectangle to the image bounds
        return (
            max(0, x1), 
            max(0, y1), 
            min(pil_image.width, x2), 
            min(pil_image.height, y2)
        )
    
    def paintEvent(self, event):
        super().paintEvent(event)
        if self.rubberBand.isVisible():
            painter = QPainter(self)
            rect = self.rubberBand.geometry()
            painter.setPen(QPen(Qt.white, 1, Qt.DotLine))
            
            # Draw the 1/3 and 2/3 guide lines
            painter.drawLine(rect.left() + rect.width()//3, rect.top(),
                             rect.left() + rect.width()//3, rect.bottom())
            painter.drawLine(rect.left() + 2*rect.width()//3, rect.top(),
                             rect.left() + 2*rect.width()//3, rect.bottom())
            painter.drawLine(rect.left(), rect.top() + rect.height()//3, 
                             rect.right(), rect.top() + rect.height()//3)
            painter.drawLine(rect.left(), rect.top() + 2*rect.height()//3, 
                             rect.right(), rect.top() + 2*rect.height()//3)