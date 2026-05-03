#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QGridLayout, QMessageBox, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter, QBrush, QLinearGradient, QPen

from config.settings import COLORS
from game import GameManager, Customer


class CustomerCollectionWidget(QWidget):
    def __init__(self, game_manager: GameManager, parent=None):
        super().__init__(parent)
        
        self.game_manager = game_manager
        self.customer_cards: list = []
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 15)
        layout.setSpacing(10)
        
        info_label = QLabel("制作香水来解锁更多顾客！")
        info_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                color: {COLORS['text_dim']};
                padding: 5px;
            }}
        """)
        info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(info_label)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
        """)
        
        scroll_content = QWidget()
        scroll_layout = QGridLayout(scroll_content)
        scroll_layout.setContentsMargins(5, 5, 5, 5)
        scroll_layout.setSpacing(15)
        
        customers = self.game_manager.get_all_customers()
        for i, customer in enumerate(customers):
            row = i // 2
            col = i % 2
            card = CustomerCard(customer, self)
            self.customer_cards.append(card)
            scroll_layout.addWidget(card, row, col)
        
        scroll_layout.setRowStretch(scroll_layout.rowCount(), 1)
        scroll.setWidget(scroll_content)
        
        layout.addWidget(scroll, stretch=1)
    
    def refresh(self):
        for card in self.customer_cards:
            card.refresh()


class CustomerCard(QFrame):
    def __init__(self, customer: Customer, parent=None):
        super().__init__(parent)
        
        self.customer = customer
        self.setMinimumHeight(130)
        self.setCursor(Qt.PointingHandCursor)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(10)
        
        top_layout = QHBoxLayout()
        top_layout.setSpacing(15)
        
        self.icon_label = CustomerIconLabel(self.customer, self)
        self.icon_label.setFixedSize(55, 55)
        top_layout.addWidget(self.icon_label)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        self.name_label = QLabel()
        self.name_label.setStyleSheet(f"""
            QLabel {{
                font-size: 16px;
                font-weight: bold;
            }}
        """)
        info_layout.addWidget(self.name_label)
        
        self.title_label = QLabel()
        self.title_label.setStyleSheet(f"""
            QLabel {{
                font-size: 13px;
            }}
        """)
        info_layout.addWidget(self.title_label)
        
        top_layout.addLayout(info_layout, stretch=1)
        
        layout.addLayout(top_layout)
        
        self.status_label = QLabel()
        self.status_label.setStyleSheet(f"""
            QLabel {{
                font-size: 12px;
                padding: 4px 10px;
                border-radius: 6px;
            }}
        """)
        layout.addWidget(self.status_label)
        
        self._update_display()
    
    def _update_display(self):
        if self.customer.unlocked:
            self.name_label.setText(self.customer.name)
            self.name_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 16px;
                    font-weight: bold;
                    color: {COLORS['text']};
                }}
            """)
            
            self.title_label.setText(self.customer.title)
            self.title_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 13px;
                    color: {COLORS['accent_light']};
                }}
            """)
            
            self.status_label.setText("✓ 已解锁")
            self.status_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 12px;
                    padding: 4px 10px;
                    border-radius: 6px;
                    background-color: {COLORS['success']};
                    color: white;
                }}
            """)
            
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['bg_light']};
                    border: 2px solid {COLORS['accent']};
                    border-radius: 12px;
                }}
                QFrame:hover {{
                    border: 2px solid {COLORS['accent_light']};
                }}
            """)
        else:
            self.name_label.setText("???")
            self.name_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 16px;
                    font-weight: bold;
                    color: {COLORS['text_dim']};
                }}
            """)
            
            self.title_label.setText("神秘顾客")
            self.title_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 13px;
                    color: {COLORS['text_dim']};
                }}
            """)
            
            self.status_label.setText(f"需要 {self.customer.unlock_score} 分解锁")
            self.status_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 12px;
                    padding: 4px 10px;
                    border-radius: 6px;
                    background-color: {COLORS['bg_medium']};
                    color: {COLORS['text_dim']};
                }}
            """)
            
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['bg_medium']};
                    border: 2px dashed {COLORS['text_dim']};
                    border-radius: 12px;
                }}
            """)
    
    def refresh(self):
        self.icon_label.refresh()
        self._update_display()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._show_details()
        super().mousePressEvent(event)
    
    def _show_details(self):
        if self.customer.unlocked:
            msg = QMessageBox(self)
            msg.setWindowTitle(f"{self.customer.name} - {self.customer.title}")
            msg.setIcon(QMessageBox.Information)
            
            details_text = f"""
{self.customer.icon} {self.customer.name} - {self.customer.title}

📝 描述：{self.customer.description}

💫 性格：{self.customer.personality}

🌸 偏好香调：{self.customer.preferred_scent}

💬 经典台词：
"{self.customer.dialogue}"

🔓 解锁分数：{self.customer.unlock_score}分
"""
            msg.setText(details_text)
            msg.setStyleSheet(f"""
                QMessageBox {{
                    background-color: {COLORS['bg_medium']};
                }}
                QLabel {{
                    color: {COLORS['text']};
                    font-size: 13px;
                }}
                QPushButton {{
                    background-color: {COLORS['accent']};
                    color: white;
                    padding: 8px 16px;
                    border-radius: 6px;
                }}
            """)
            msg.exec_()
        else:
            QMessageBox.information(
                self, "未解锁",
                f"这位顾客还未解锁！\n\n需要制作评分达到 {self.customer.unlock_score} 分的对应香水来解锁。"
            )


class CustomerIconLabel(QLabel):
    def __init__(self, customer: Customer, parent=None):
        super().__init__(parent)
        self.customer = customer
        self.setMinimumSize(50, 50)
    
    def refresh(self):
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        x = 0
        y = 0
        width = self.width()
        height = self.height()
        
        if self.customer.unlocked:
            gradient = QLinearGradient(x, y, x, y + height)
            gradient.setColorAt(0, QColor(COLORS['accent_light']))
            gradient.setColorAt(1, QColor(COLORS['accent']))
            
            painter.setBrush(QBrush(gradient))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(x + 2, y + 2, width - 4, height - 4)
            
            painter.setPen(QPen(QColor(255, 255, 255, 80), 2))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(x + 5, y + 5, width - 10, height - 10)
            
            painter.setPen(QColor(255, 255, 255))
            font = painter.font()
            font.setPointSize(20)
            painter.setFont(font)
            painter.drawText(x, y, width, height, Qt.AlignCenter, self.customer.icon)
        else:
            locked_color = QColor(COLORS['text_dim'])
            
            painter.setBrush(QBrush(locked_color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(x + 2, y + 2, width - 4, height - 4)
            
            painter.setPen(QPen(QColor(255, 255, 255, 50), 2, Qt.DashLine))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(x + 5, y + 5, width - 10, height - 10)
            
            painter.setPen(QColor(255, 255, 255, 150))
            font = painter.font()
            font.setPointSize(18)
            painter.setFont(font)
            painter.drawText(x, y, width, height, Qt.AlignCenter, "🔒")
        
        painter.end()
