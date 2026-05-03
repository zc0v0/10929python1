#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QWidget
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QSize, QEasingCurve
from PyQt5.QtGui import (
    QColor, QPainter, QBrush, QLinearGradient,
    QRadialGradient, QFont, QPen, QPixmap
)

from config.settings import COLORS, SCORE_PERFECT, SCORE_GOOD, SCORE_OK
from game import PerfumeResult


class ResultDialog(QDialog):
    def __init__(self, result: PerfumeResult, parent=None):
        super().__init__(parent)
        
        self.result = result
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)
        
        self._setup_ui()
        self._start_animation()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        main_frame = QFrame()
        main_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-radius: 20px;
                border: 3px solid {self._get_grade_color()};
            }}
        """)
        main_frame.setMinimumWidth(400)
        
        main_layout = QVBoxLayout(main_frame)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        title_layout = QHBoxLayout()
        title_layout.setSpacing(15)
        
        self.perfume_display = PerfumeDisplay(self.result.color, self)
        self.perfume_display.setFixedSize(100, 130)
        title_layout.addWidget(self.perfume_display)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)
        
        self.name_label = QLabel(self.result.name)
        self.name_label.setStyleSheet(f"""
            QLabel {{
                font-size: 32px;
                font-weight: bold;
                color: {self._get_grade_color()};
            }}
        """)
        info_layout.addWidget(self.name_label)
        
        self.grade_label = QLabel(f"「{self.result.grade}」")
        self.grade_label.setStyleSheet(f"""
            QLabel {{
                font-size: 24px;
                font-weight: bold;
                color: {self._get_grade_color()};
            }}
        """)
        info_layout.addWidget(self.grade_label)
        
        score_layout = QHBoxLayout()
        score_layout.setSpacing(10)
        
        score_label = QLabel("评分:")
        score_label.setStyleSheet(f"""
            QLabel {{
                font-size: 18px;
                color: {COLORS['text_dim']};
            }}
        """)
        score_layout.addWidget(score_label)
        
        self.score_value_label = QLabel(str(self.result.score))
        self.score_value_label.setStyleSheet(f"""
            QLabel {{
                font-size: 28px;
                font-weight: bold;
                color: {self._get_grade_color()};
            }}
        """)
        score_layout.addWidget(self.score_value_label)
        
        max_label = QLabel("/ 100")
        max_label.setStyleSheet(f"""
            QLabel {{
                font-size: 18px;
                color: {COLORS['text_dim']};
            }}
        """)
        score_layout.addWidget(max_label)
        
        info_layout.addLayout(score_layout)
        info_layout.addStretch()
        
        title_layout.addLayout(info_layout, stretch=1)
        main_layout.addLayout(title_layout)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border: none;
                height: 2px;
            }}
        """)
        main_layout.addWidget(separator)
        
        self.desc_label = QLabel(self.result.description)
        self.desc_label.setStyleSheet(f"""
            QLabel {{
                font-size: 16px;
                color: {COLORS['text']};
                padding: 5px;
            }}
        """)
        self.desc_label.setWordWrap(True)
        self.desc_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.desc_label)
        
        if self.result.unlocked_customer:
            customer_frame = self._create_customer_unlock_frame()
            main_layout.addWidget(customer_frame)
        
        if self.result.matched_recipe:
            recipe_frame = self._create_recipe_match_frame()
            main_layout.addWidget(recipe_frame)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        
        self.ok_btn = QPushButton("✨ 太棒了！")
        self.ok_btn.setMinimumHeight(55)
        self.ok_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._get_grade_color()};
                border: none;
                border-radius: 12px;
                padding: 14px 35px;
                font-size: 18px;
                font-weight: bold;
                color: white;
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_light']};
            }}
        """)
        self.ok_btn.clicked.connect(self.accept)
        buttons_layout.addWidget(self.ok_btn)
        
        main_layout.addLayout(buttons_layout)
        
        layout.addWidget(main_frame)
    
    def _create_customer_unlock_frame(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border-radius: 12px;
                border: 2px solid {COLORS['success']};
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        
        unlock_title = QLabel("🎉 解锁新顾客！")
        unlock_title.setStyleSheet(f"""
            QLabel {{
                font-size: 20px;
                font-weight: bold;
                color: {COLORS['success']};
            }}
        """)
        unlock_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(unlock_title)
        
        customer = self.result.unlocked_customer
        
        customer_info = QLabel(f"{customer.icon} {customer.name} - {customer.title}")
        customer_info.setStyleSheet(f"""
            QLabel {{
                font-size: 18px;
                font-weight: bold;
                color: {COLORS['text']};
            }}
        """)
        customer_info.setAlignment(Qt.AlignCenter)
        layout.addWidget(customer_info)
        
        dialogue_label = QLabel(f'"{customer.dialogue}"')
        dialogue_label.setStyleSheet(f"""
            QLabel {{
                font-size: 15px;
                color: {COLORS['text_dim']};
                font-style: italic;
            }}
        """)
        dialogue_label.setWordWrap(True)
        dialogue_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(dialogue_label)
        
        return frame
    
    def _create_recipe_match_frame(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border-radius: 12px;
                border: 2px solid {COLORS['accent']};
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)
        
        recipe_title = QLabel("📖 配方匹配成功！")
        recipe_title.setStyleSheet(f"""
            QLabel {{
                font-size: 18px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        layout.addWidget(recipe_title)
        
        recipe = self.result.matched_recipe
        ingredients_list = []
        for ing_id, count in recipe.ingredients.items():
            from game import GameManager
            gm = GameManager()
            ing = gm.get_ingredient(ing_id)
            if ing:
                ingredients_list.append(f"{ing.name} x{count}")
        
        ingredients_text = "配方: " + ", ".join(ingredients_list)
        ingredients_label = QLabel(ingredients_text)
        ingredients_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                color: {COLORS['text_dim']};
            }}
        """)
        layout.addWidget(ingredients_label)
        
        return frame
    
    def _get_grade_color(self) -> str:
        if self.result.score >= SCORE_PERFECT:
            return COLORS['success']
        elif self.result.score >= SCORE_GOOD:
            return COLORS['warning']
        elif self.result.score >= SCORE_OK:
            return COLORS['accent_light']
        else:
            return COLORS['text_dim']
    
    def _start_animation(self):
        self.show_animation = QPropertyAnimation(self, b"windowOpacity")
        self.show_animation.setDuration(500)
        self.show_animation.setStartValue(0.0)
        self.show_animation.setEndValue(1.0)
        self.show_animation.setEasingCurve(QEasingCurve.OutCubic)
        self.show_animation.start()


class PerfumeDisplay(QLabel):
    def __init__(self, color: str, parent=None):
        super().__init__(parent)
        self.color = color
        self.setMinimumSize(100, 130)
        self.sparkle_phase = 0.0
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_sparkle)
        self.timer.start(50)
    
    def _update_sparkle(self):
        self.sparkle_phase += 0.1
        if self.sparkle_phase > 6.28:
            self.sparkle_phase = 0.0
        self.update()
    
    def paintEvent(self, event):
        import math
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        x = 0
        y = 0
        width = self.width()
        height = self.height()
        
        bottle_color = QColor(self.color)
        lighter_color = bottle_color.lighter(130)
        darker_color = bottle_color.darker(140)
        
        neck_height = int(height * 0.22)
        neck_width = int(width * 0.35)
        body_y = int(y + neck_height)
        body_height = int(height - neck_height)
        
        body_gradient = QLinearGradient(x, body_y, x + width, body_y + body_height)
        body_gradient.setColorAt(0, lighter_color)
        body_gradient.setColorAt(0.4, bottle_color)
        body_gradient.setColorAt(1, darker_color)
        
        painter.setBrush(QBrush(body_gradient))
        painter.setPen(Qt.NoPen)
        
        body_rect_x = int(x + 8)
        body_rect_y = int(body_y + 8)
        body_rect_width = int(width - 16)
        body_rect_height = int(body_height - 16)
        
        painter.drawRoundedRect(body_rect_x, body_rect_y, 
                                 body_rect_width, body_rect_height, 15, 15)
        
        neck_x = int(x + (width - neck_width) // 2)
        neck_rect_x = int(neck_x + 10)
        neck_rect_y = int(y + 8)
        neck_rect_width = int(neck_width - 20)
        neck_rect_height = int(neck_height - 8)
        
        neck_gradient = QLinearGradient(neck_rect_x, neck_rect_y, 
                                         neck_rect_x + neck_rect_width, 
                                         neck_rect_y + neck_rect_height)
        neck_gradient.setColorAt(0, lighter_color)
        neck_gradient.setColorAt(1, bottle_color)
        
        painter.setBrush(QBrush(neck_gradient))
        painter.drawRoundedRect(neck_rect_x, neck_rect_y, 
                                 neck_rect_width, neck_rect_height, 5, 5)
        
        cap_gradient = QLinearGradient(neck_rect_x, y, neck_rect_x + neck_rect_width, y + 10)
        cap_gradient.setColorAt(0, QColor(180, 180, 180))
        cap_gradient.setColorAt(1, QColor(100, 100, 100))
        
        painter.setBrush(QBrush(cap_gradient))
        painter.drawRoundedRect(int(neck_rect_x - 3), int(y + 2), 
                                 int(neck_rect_width + 6), 12, 4, 4)
        
        highlight_x = int(x + 15)
        highlight_y = int(body_rect_y + 10)
        highlight_width = int(width * 0.2)
        highlight_height = int(body_rect_height - 20)
        
        highlight_gradient = QLinearGradient(highlight_x, highlight_y, 
                                              highlight_x + highlight_width, 
                                              highlight_y + highlight_height)
        highlight_gradient.setColorAt(0, QColor(255, 255, 255, 150))
        highlight_gradient.setColorAt(1, QColor(255, 255, 255, 0))
        
        painter.setBrush(QBrush(highlight_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(highlight_x, highlight_y, 
                                 highlight_width, highlight_height, 8, 8)
        
        sparkle_opacity = int(150 + 100 * math.sin(self.sparkle_phase))
        painter.setBrush(QBrush(QColor(255, 255, 255, sparkle_opacity)))
        painter.drawEllipse(int(x + 25), int(body_rect_y + 15), 12, 12)
        
        sparkle_opacity2 = int(100 + 80 * math.sin(self.sparkle_phase + 2))
        painter.setBrush(QBrush(QColor(255, 255, 255, sparkle_opacity2)))
        painter.drawEllipse(int(x + 35), int(body_rect_y + 40), 8, 8)
        
        glow_gradient = QRadialGradient(width // 2, height // 2, width // 2)
        glow_gradient.setColorAt(0, QColor(bottle_color.red(), bottle_color.green(), bottle_color.blue(), 50))
        glow_gradient.setColorAt(1, QColor(0, 0, 0, 0))
        
        painter.setBrush(QBrush(glow_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(x, y, width, height)
        
        painter.end()
