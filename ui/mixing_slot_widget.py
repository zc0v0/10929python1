#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import (
    QColor, QPainter, QBrush, QLinearGradient,
    QDragEnterEvent, QDropEvent, QPaintEvent
)

from config.settings import COLORS
from game import Ingredient


class MixingSlotWidget(QFrame):
    slot_clicked = pyqtSignal(int)
    slot_dropped = pyqtSignal(int, str)
    
    def __init__(self, slot_index: int, parent=None):
        super().__init__(parent)
        
        self.slot_index = slot_index
        self.ingredient_id: str | None = None
        self.ingredient: Ingredient | None = None
        
        self.setFixedSize(110, 135)
        self.setAcceptDrops(True)
        self.setCursor(Qt.PointingHandCursor)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        self.bottle_label = SlotBottleLabel(self)
        layout.addWidget(self.bottle_label, stretch=1)
        
        self.name_label = QLabel("空槽位")
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                color: {COLORS['text_dim']};
            }}
        """)
        layout.addWidget(self.name_label)
        
        self._update_style()
    
    def _update_style(self):
        if self.ingredient_id:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['bg_light']};
                    border: 1px solid {COLORS['accent']};
                    border-radius: 16px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['bg_medium']};
                    border: 1px solid {COLORS['border_subtle']};
                    border-radius: 16px;
                }}
            """)
    
    def set_ingredient(self, ingredient: Ingredient | None):
        self.ingredient = ingredient
        if ingredient:
            self.ingredient_id = ingredient.id
            self.name_label.setText(ingredient.name)
            self.name_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 14px;
                    color: {COLORS['text']};
                    font-weight: bold;
                }}
            """)
            self.bottle_label.set_color(ingredient.color)
        else:
            self.ingredient_id = None
            self.name_label.setText("空槽位")
            self.name_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 14px;
                    color: {COLORS['text_dim']};
                }}
            """)
            self.bottle_label.set_color(None)
        
        self._update_style()
    
    def clear_ingredient(self):
        self.set_ingredient(None)
    
    def enterEvent(self, event):
        if self.ingredient_id:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['card_bg']};
                    border: 2px solid {COLORS['accent']};
                    border-radius: 16px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['bg_light']};
                    border: 2px dashed {COLORS['accent']};
                    border-radius: 16px;
                }}
            """)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self._update_style()
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.slot_clicked.emit(self.slot_index)
        super().mousePressEvent(event)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasText():
            text = event.mimeData().text()
            if text.startswith("ingredient:"):
                if self.ingredient_id is None:
                    event.acceptProposedAction()
                    self.setStyleSheet(f"""
                        QFrame {{
                            background-color: {COLORS['bg_light']};
                            border: 2px solid {COLORS['accent']};
                            border-radius: 16px;
                        }}
                    """)
    
    def dragLeaveEvent(self, event):
        self._update_style()
        super().dragLeaveEvent(event)
    
    def dropEvent(self, event: QDropEvent):
        self._update_style()
        if event.mimeData().hasText():
            text = event.mimeData().text()
            if text.startswith("ingredient:"):
                ingredient_id = text.split(":")[1]
                if self.ingredient_id is None:
                    self.slot_dropped.emit(self.slot_index, ingredient_id)
                    event.acceptProposedAction()
    
    def dragMoveEvent(self, event):
        if event.mimeData().hasText():
            text = event.mimeData().text()
            if text.startswith("ingredient:"):
                if self.ingredient_id is None:
                    event.acceptProposedAction()


class SlotBottleLabel(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.color: str | None = None
        self.setMinimumSize(86, 100)
    
    def set_color(self, color: str | None):
        self.color = color
        self.update()
    
    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        x = 0
        y = 0
        width = self.width()
        height = self.height()
        
        if self.color:
            bottle_color = QColor(self.color)
            lighter_color = bottle_color.lighter(120)
            darker_color = bottle_color.darker(130)
            
            neck_height = int(height * 0.2)
            neck_width = int(width * 0.4)
            body_y = int(y + neck_height)
            body_height = int(height - neck_height)
            
            body_gradient = QLinearGradient(x, body_y, x + width, body_y + body_height)
            body_gradient.setColorAt(0, lighter_color)
            body_gradient.setColorAt(0.5, bottle_color)
            body_gradient.setColorAt(1, darker_color)
            
            painter.setBrush(QBrush(body_gradient))
            painter.setPen(Qt.NoPen)
            
            body_rect_x = int(x + 5)
            body_rect_y = int(body_y + 5)
            body_rect_width = int(width - 10)
            body_rect_height = int(body_height - 10)
            
            painter.drawRoundedRect(body_rect_x, body_rect_y, 
                                     body_rect_width, body_rect_height, 12, 12)
            
            neck_x = int(x + (width - neck_width) // 2)
            neck_rect_x = int(neck_x + 8)
            neck_rect_y = int(y + 5)
            neck_rect_width = int(neck_width - 16)
            neck_rect_height = int(neck_height - 5)
            
            neck_gradient = QLinearGradient(neck_rect_x, neck_rect_y, 
                                             neck_rect_x + neck_rect_width, 
                                             neck_rect_y + neck_rect_height)
            neck_gradient.setColorAt(0, lighter_color)
            neck_gradient.setColorAt(1, bottle_color)
            
            painter.setBrush(QBrush(neck_gradient))
            painter.drawRoundedRect(neck_rect_x, neck_rect_y, 
                                     neck_rect_width, neck_rect_height, 4, 4)
            
            highlight_x = int(x + 12)
            highlight_y = int(body_rect_y + 10)
            highlight_width = int(width * 0.22)
            highlight_height = int(body_rect_height - 20)
            
            highlight_gradient = QLinearGradient(highlight_x, highlight_y, 
                                                  highlight_x + highlight_width, 
                                                  highlight_y + highlight_height)
            highlight_gradient.setColorAt(0, QColor(255, 255, 255, 140))
            highlight_gradient.setColorAt(1, QColor(255, 255, 255, 0))
            
            painter.setBrush(QBrush(highlight_gradient))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(highlight_x, highlight_y, 
                                     highlight_width, highlight_height, 6, 6)
            
            painter.setBrush(QBrush(QColor(255, 255, 255, 110)))
            painter.drawEllipse(int(x + 20), int(body_rect_y + 18), 12, 12)
        else:
            painter.setBrush(QBrush(QColor(COLORS['bg_light'])))
            painter.setPen(Qt.NoPen)
            
            body_rect_x = int(x + 5)
            body_rect_y = int(y + 20)
            body_rect_width = int(width - 10)
            body_rect_height = int(height - 25)
            
            painter.drawRoundedRect(body_rect_x, body_rect_y, 
                                     body_rect_width, body_rect_height, 12, 12)
            
            painter.setPen(QColor(COLORS['text_dim']))
            font = painter.font()
            font.setPointSize(28)
            painter.setFont(font)
            painter.drawText(body_rect_x, body_rect_y, 
                             body_rect_width, body_rect_height, 
                             Qt.AlignCenter, "+")
        
        painter.end()
