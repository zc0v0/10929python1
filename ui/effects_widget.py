#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import math
import random
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt5.QtGui import (
    QPainter, QColor, QBrush, QPen, QRadialGradient,
    QLinearGradient, QConicalGradient, QPainterPath
)


class Particle:
    def __init__(self, x: float, y: float, color: QColor):
        self.x = x
        self.y = y
        self.vx = (random.random() - 0.5) * 8
        self.vy = (random.random() - 0.5) * 8 - 3
        self.life = 1.0
        self.decay = 0.015 + random.random() * 0.01
        self.size = 5 + random.random() * 15
        self.color = color
        self.angle = random.random() * 360
        self.rotation_speed = (random.random() - 0.5) * 5
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.life -= self.decay
        self.angle += self.rotation_speed
        self.size *= 0.99
    
    def is_alive(self) -> bool:
        return self.life > 0


class Sparkle:
    def __init__(self, x: float, y: float, color: QColor):
        self.x = x
        self.y = y
        self.life = 1.0
        self.decay = 0.02 + random.random() * 0.02
        self.size = 2 + random.random() * 4
        self.color = color
        self.branches = 4 + random.randint(0, 4)


class EffectsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.particles: list = []
        self.sparkles: list = []
        
        self.mixing_animation = False
        self.mixing_phase = 0.0
        self.success_animation = False
        self.success_phase = 0.0
        self.success_color = QColor(255, 215, 0)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_effects)
        self.timer.start(16)
        
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self._heart_particles: list = []
    
    def show_mixing_effect(self):
        self.mixing_animation = True
        self.mixing_phase = 0.0
        
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        colors = [
            QColor(255, 182, 193),
            QColor(176, 224, 230),
            QColor(255, 218, 185),
            QColor(221, 160, 221),
            QColor(152, 251, 152),
        ]
        
        for _ in range(30):
            angle = random.random() * 2 * math.pi
            radius = 50 + random.random() * 100
            x = center_x + math.cos(angle) * radius
            y = center_y + math.sin(angle) * radius
            color = random.choice(colors)
            self.particles.append(Particle(x, y, color))
    
    def show_success_effect(self, color_hex: str):
        self.success_animation = True
        self.success_phase = 0.0
        self.success_color = QColor(color_hex)
        
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        colors = [
            QColor(color_hex),
            QColor(255, 215, 0),
            QColor(255, 105, 180),
            QColor(138, 43, 226),
            QColor(0, 191, 255),
            QColor(50, 205, 50),
        ]
        
        for _ in range(80):
            angle = random.random() * 2 * math.pi
            radius = random.random() * 50
            x = center_x + math.cos(angle) * radius
            y = center_y + math.sin(angle) * radius
            color = random.choice(colors)
            self.particles.append(Particle(x, y, color))
        
        for _ in range(20):
            angle = random.random() * 2 * math.pi
            radius = random.random() * 100
            x = center_x + math.cos(angle) * radius
            y = center_y + math.sin(angle) * radius
            color = random.choice(colors)
            self.sparkles.append(Sparkle(x, y, color))
    
    def _update_effects(self):
        if self.mixing_animation:
            self.mixing_phase += 0.05
            if self.mixing_phase > 2.0:
                self.mixing_animation = False
        
        if self.success_animation:
            self.success_phase += 0.03
            if self.success_phase > 3.0:
                self.success_animation = False
        
        for particle in self.particles[:]:
            particle.update()
            if not particle.is_alive():
                self.particles.remove(particle)
        
        for sparkle in self.sparkles[:]:
            sparkle.life -= sparkle.decay
            if sparkle.life <= 0:
                self.sparkles.remove(sparkle)
        
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        if self.mixing_animation:
            self._paint_mixing_animation(painter)
        
        if self.success_animation:
            self._paint_success_animation(painter)
        
        for particle in self.particles:
            self._paint_particle(painter, particle)
        
        for sparkle in self.sparkles:
            self._paint_sparkle(painter, sparkle)
        
        painter.end()
    
    def _paint_mixing_animation(self, painter: QPainter):
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        opacity = 0.5 * (1 - abs(self.mixing_phase - 1.0))
        
        painter.save()
        painter.setOpacity(opacity)
        
        gradient = QRadialGradient(center_x, center_y, 200)
        gradient.setColorAt(0, QColor(255, 182, 193, 150))
        gradient.setColorAt(0.5, QColor(176, 224, 230, 100))
        gradient.setColorAt(1, QColor(255, 218, 185, 0))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        
        scale = 0.5 + self.mixing_phase * 0.5
        painter.translate(center_x, center_y)
        painter.scale(scale, scale)
        painter.rotate(self.mixing_phase * 180)
        painter.drawEllipse(-150, -150, 300, 300)
        
        painter.restore()
    
    def _paint_success_animation(self, painter: QPainter):
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        phase = min(self.success_phase, 1.0)
        fade_phase = max(0, self.success_phase - 1.0) / 2.0
        opacity = 1.0 - fade_phase
        
        painter.save()
        painter.setOpacity(opacity * 0.6)
        
        ring_size = 50 + phase * 400
        gradient = QRadialGradient(center_x, center_y, ring_size)
        gradient.setColorAt(0, QColor(255, 215, 0, 0))
        gradient.setColorAt(0.8, QColor(255, 215, 0, 100))
        gradient.setColorAt(1, QColor(255, 215, 0, 0))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(center_x, center_y), ring_size, ring_size)
        
        painter.restore()
        
        if phase > 0.3:
            star_phase = (phase - 0.3) / 0.7
            painter.save()
            painter.setOpacity(opacity * star_phase)
            
            colors = [
                self.success_color,
                QColor(255, 215, 0),
                QColor(255, 105, 180),
            ]
            
            for i in range(8):
                angle = i * math.pi / 4 + self.success_phase * 2
                distance = 100 + star_phase * 200
                x = center_x + math.cos(angle) * distance
                y = center_y + math.sin(angle) * distance
                
                color = colors[i % len(colors)]
                self._paint_star(painter, x, y, 15 + star_phase * 20, color)
            
            painter.restore()
    
    def _paint_star(self, painter: QPainter, x: float, y: float, size: float, color: QColor):
        path = QPainterPath()
        
        for i in range(10):
            angle = i * math.pi / 5 - math.pi / 2
            radius = size if i % 2 == 0 else size * 0.4
            
            px = x + math.cos(angle) * radius
            py = y + math.sin(angle) * radius
            
            if i == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        
        path.closeSubpath()
        
        gradient = QRadialGradient(x, y, size)
        gradient.setColorAt(0, color)
        gradient.setColorAt(1, QColor(color.red(), color.green(), color.blue(), 0))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawPath(path)
    
    def _paint_particle(self, painter: QPainter, particle: Particle):
        painter.save()
        painter.setOpacity(particle.life)
        
        gradient = QRadialGradient(particle.x, particle.y, particle.size)
        gradient.setColorAt(0, particle.color)
        gradient.setColorAt(1, QColor(
            particle.color.red(),
            particle.color.green(),
            particle.color.blue(),
            0
        ))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        
        painter.translate(particle.x, particle.y)
        painter.rotate(particle.angle)
        painter.drawEllipse(QPointF(0, 0), particle.size, particle.size)
        
        painter.restore()
    
    def _paint_sparkle(self, painter: QPainter, sparkle: Sparkle):
        painter.save()
        painter.setOpacity(sparkle.life)
        
        pen = QPen(sparkle.color)
        pen.setWidthF(1.5)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        
        for i in range(sparkle.branches):
            angle = i * 2 * math.pi / sparkle.branches
            length = sparkle.size * (2 + sparkle.life * 3)
            
            x1 = sparkle.x
            y1 = sparkle.y
            x2 = sparkle.x + math.cos(angle) * length
            y2 = sparkle.y + math.sin(angle) * length
            
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        
        painter.restore()
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.parent():
            self.setGeometry(self.parent().rect())
