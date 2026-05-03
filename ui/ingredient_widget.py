#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
)
from PyQt5.QtCore import Qt, QMimeData, pyqtSignal, QPoint
from PyQt5.QtGui import (
    QColor, QPainter, QPen, QBrush, QLinearGradient,
    QRadialGradient, QDrag, QPixmap, QFont
)

from config.settings import COLORS
from game import Ingredient, GameManager


class IngredientWidget(QFrame):
    ingredient_clicked = pyqtSignal(str)
    
    def __init__(self, ingredient: Ingredient, parent=None):
        super().__init__(parent)
        
        self.ingredient = ingredient
        self.game_manager = GameManager()
        
        self.setMinimumHeight(100)
        self.setMaximumHeight(120)
        self.setCursor(Qt.PointingHandCursor)
        
        self._setup_ui()
        self._update_style()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(18)
        
        self.bottle_label = BottleLabel(self.ingredient.color, self)
        self.bottle_label.setFixedSize(70, 80)
        layout.addWidget(self.bottle_label)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(6)
        
        name_layout = QHBoxLayout()
        name_layout.setSpacing(10)
        
        self.name_label = QLabel(self.ingredient.name)
        self.name_label.setStyleSheet(f"""
            QLabel {{
                font-size: 17px;
                font-weight: bold;
                color: {COLORS['text']};
            }}
        """)
        name_layout.addWidget(self.name_label)
        
        self.rarity_label = QLabel(self._get_rarity_text())
        self.rarity_label.setStyleSheet(self._get_rarity_style())
        name_layout.addWidget(self.rarity_label)
        
        name_layout.addStretch()
        
        info_layout.addLayout(name_layout)
        
        self.desc_label = QLabel(self.ingredient.description)
        self.desc_label.setStyleSheet(f"""
            QLabel {{
                font-size: 12px;
                color: {COLORS['text_dim']};
            }}
        """)
        self.desc_label.setWordWrap(True)
        info_layout.addWidget(self.desc_label)
        
        count_layout = QHBoxLayout()
        count_layout.setSpacing(12)
        
        self.count_label = QLabel()
        self.count_label.setStyleSheet(f"""
            QLabel {{
                font-size: 13px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        count_layout.addWidget(self.count_label)
        
        hint_label = QLabel("✨ 点击或拖拽添加")
        hint_label.setStyleSheet(f"""
            QLabel {{
                font-size: 11px;
                color: {COLORS['text_dim']};
            }}
        """)
        count_layout.addWidget(hint_label)
        
        count_layout.addStretch()
        
        info_layout.addLayout(count_layout)
        
        layout.addLayout(info_layout, stretch=1)
        
        self.update_count()
    
    def _get_rarity_text(self) -> str:
        rarity_map = {
            "common": "普通",
            "uncommon": "稀有",
            "rare": "珍贵"
        }
        return rarity_map.get(self.ingredient.rarity, "普通")
    
    def _get_rarity_style(self) -> str:
        color_map = {
            "common": COLORS['text_dim'],
            "uncommon": COLORS['warning'],
            "rare": COLORS['accent_light']
        }
        bg_map = {
            "common": COLORS['bg_light'],
            "uncommon": f"{COLORS['warning']}30",
            "rare": f"{COLORS['accent_light']}40"
        }
        color = color_map.get(self.ingredient.rarity, COLORS['text_dim'])
        bg = bg_map.get(self.ingredient.rarity, COLORS['bg_light'])
        return f"""
            QLabel {{
                font-size: 11px;
                font-weight: bold;
                color: {color};
                background-color: {bg};
                padding: 4px 10px;
                border-radius: 6px;
            }}
        """
    
    def _update_style(self):
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border: 1px solid {COLORS['border_subtle']};
                border-radius: 14px;
            }}
            QFrame:hover {{
                background-color: {COLORS['card_bg']};
                border: 1px solid {COLORS['accent']};
            }}
        """)
    
    def update_count(self):
        count = self.game_manager.inventory.get(self.ingredient.id, 0)
        self.count_label.setText(f"库存: {count}")
        
        if count <= 0:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['bg_light']};
                    border: 1px solid {COLORS['border_subtle']};
                    border-radius: 14px;
                }}
            """)
            self.setCursor(Qt.ForbiddenCursor)
            self.setGraphicsEffect(None)
        else:
            self._update_style()
            self.setCursor(Qt.PointingHandCursor)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            count = self.game_manager.inventory.get(self.ingredient.id, 0)
            if count > 0:
                self.drag_start_position = event.pos()
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.LeftButton):
            return
        
        if not hasattr(self, 'drag_start_position'):
            return
        
        if (event.pos() - self.drag_start_position).manhattanLength() < 10:
            return
        
        count = self.game_manager.inventory.get(self.ingredient.id, 0)
        if count <= 0:
            return
        
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(f"ingredient:{self.ingredient.id}")
        drag.setMimeData(mime_data)
        
        pixmap = QPixmap(60, 70)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        self._draw_bottle(painter, 0, 0, 60, 70, self.ingredient.color)
        painter.end()
        drag.setPixmap(pixmap)
        drag.setHotSpot(QPoint(30, 35))
        
        drag.exec_(Qt.CopyAction | Qt.MoveAction)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            count = self.game_manager.inventory.get(self.ingredient.id, 0)
            if count > 0:
                self.ingredient_clicked.emit(self.ingredient.id)
        super().mouseReleaseEvent(event)
    
    def _draw_bottle(self, painter: QPainter, x: int, y: int, 
                      width: int, height: int, color: str):
        painter.setRenderHint(QPainter.Antialiasing)
        
        bottle_color = QColor(color)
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
        
        body_rect_x = int(x + 2)
        body_rect_y = int(body_y + 5)
        body_rect_width = int(width - 4)
        body_rect_height = int(body_height - 10)
        
        painter.drawRoundedRect(body_rect_x, body_rect_y, 
                                 body_rect_width, body_rect_height, 10, 10)
        
        neck_x = int(x + (width - neck_width) // 2)
        neck_rect_x = int(neck_x + 5)
        neck_rect_y = int(y + 5)
        neck_rect_width = int(neck_width - 10)
        neck_rect_height = int(neck_height - 5)
        
        neck_gradient = QLinearGradient(neck_rect_x, neck_rect_y, 
                                         neck_rect_x + neck_rect_width, 
                                         neck_rect_y + neck_rect_height)
        neck_gradient.setColorAt(0, lighter_color)
        neck_gradient.setColorAt(1, bottle_color)
        
        painter.setBrush(QBrush(neck_gradient))
        painter.drawRoundedRect(neck_rect_x, neck_rect_y, 
                                 neck_rect_width, neck_rect_height, 3, 3)
        
        highlight_x = int(x + 8)
        highlight_y = int(body_rect_y + 5)
        highlight_width = int(width * 0.2)
        highlight_height = int(body_rect_height - 10)
        
        highlight_gradient = QLinearGradient(highlight_x, highlight_y, 
                                              highlight_x + highlight_width, 
                                              highlight_y + highlight_height)
        highlight_gradient.setColorAt(0, QColor(255, 255, 255, 100))
        highlight_gradient.setColorAt(1, QColor(255, 255, 255, 0))
        
        painter.setBrush(QBrush(highlight_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(highlight_x, highlight_y, 
                                 highlight_width, highlight_height, 5, 5)
        
        painter.setBrush(QBrush(QColor(255, 255, 255, 80)))
        painter.drawEllipse(int(x + 12), int(body_rect_y + 10), 8, 8)


class BottleLabel(QLabel):
    def __init__(self, color: str, parent=None):
        super().__init__(parent)
        self.color = color
        self.setMinimumSize(60, 70)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        x = 0
        y = 0
        width = self.width()
        height = self.height()
        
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
        
        body_rect_x = int(x + 2)
        body_rect_y = int(body_y + 5)
        body_rect_width = int(width - 4)
        body_rect_height = int(body_height - 10)
        
        painter.drawRoundedRect(body_rect_x, body_rect_y, 
                                 body_rect_width, body_rect_height, 10, 10)
        
        neck_x = int(x + (width - neck_width) // 2)
        neck_rect_x = int(neck_x + 5)
        neck_rect_y = int(y + 5)
        neck_rect_width = int(neck_width - 10)
        neck_rect_height = int(neck_height - 5)
        
        neck_gradient = QLinearGradient(neck_rect_x, neck_rect_y, 
                                         neck_rect_x + neck_rect_width, 
                                         neck_rect_y + neck_rect_height)
        neck_gradient.setColorAt(0, lighter_color)
        neck_gradient.setColorAt(1, bottle_color)
        
        painter.setBrush(QBrush(neck_gradient))
        painter.drawRoundedRect(neck_rect_x, neck_rect_y, 
                                 neck_rect_width, neck_rect_height, 3, 3)
        
        highlight_x = int(x + 8)
        highlight_y = int(body_rect_y + 5)
        highlight_width = int(width * 0.2)
        highlight_height = int(body_rect_height - 10)
        
        highlight_gradient = QLinearGradient(highlight_x, highlight_y, 
                                              highlight_x + highlight_width, 
                                              highlight_y + highlight_height)
        highlight_gradient.setColorAt(0, QColor(255, 255, 255, 100))
        highlight_gradient.setColorAt(1, QColor(255, 255, 255, 0))
        
        painter.setBrush(QBrush(highlight_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(highlight_x, highlight_y, 
                                 highlight_width, highlight_height, 5, 5)
        
        painter.setBrush(QBrush(QColor(255, 255, 255, 80)))
        painter.drawEllipse(int(x + 12), int(body_rect_y + 10), 8, 8)
        
        painter.end()
