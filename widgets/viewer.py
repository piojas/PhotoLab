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
            # Anulowanie zaznaczenia prawym kliknięciem
            self.rubberBand.hide()
            self.selection_rect = QRect()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton: # Tylko gdy lewy przycisk jest wciśnięty
            self.selection_rect = QRect(self.origin, event.pos()).normalized()
            self.rubberBand.setGeometry(self.selection_rect)

    def get_actual_crop_rect(self, pil_image):
        if not self.rubberBand.isVisible() or not self.pixmap():
            return None

        rect = self.rubberBand.geometry()
        
        # Rozmiar wyświetlanej pixmapy (wyskalowanej)
        pw = self.pixmap().width()
        ph = self.pixmap().height()
        
        # Marginesy (miejsce, gdzie jest czarne tło, a nie zdjęcie)
        offset_x = (self.width() - pw) / 2
        offset_y = (self.height() - ph) / 2
        
        # Relatywne współrzędne (0.0 do 1.0) względem SAMEGO zdjęcia
        # Odejmujemy offset, żeby (0,0) było rogiem zdjęcia, a nie widżetu
        rx1 = (rect.left() - offset_x) / pw
        ry1 = (rect.top() - offset_y) / ph
        rx2 = (rect.right() - offset_x) / pw
        ry2 = (rect.bottom() - offset_y) / ph
        
        # Przeliczamy na piksele oryginału
        x1 = int(rx1 * pil_image.width)
        y1 = int(ry1 * pil_image.height)
        x2 = int(rx2 * pil_image.width)
        y2 = int(ry2 * pil_image.height)
        
        # Zabezpieczenie przed wyjściem poza zakres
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
            
            # Rysujemy linie 1/3 i 2/3
            painter.drawLine(rect.left() + rect.width()//3, rect.top(), 
                             rect.left() + rect.width()//3, rect.bottom())
            painter.drawLine(rect.left() + 2*rect.width()//3, rect.top(), 
                             rect.left() + 2*rect.width()//3, rect.bottom())
            painter.drawLine(rect.left(), rect.top() + rect.height()//3, 
                             rect.right(), rect.top() + rect.height()//3)
            painter.drawLine(rect.left(), rect.top() + 2*rect.height()//3, 
                             rect.right(), rect.top() + 2*rect.height()//3)