#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QScrollArea, QFrame, QLabel, QPushButton, QSplitter,
    QStackedWidget, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor

from config.settings import COLORS, MAX_MIX_SLOTS
from game import GameManager
from ui.ingredient_widget import IngredientWidget
from ui.mixing_slot_widget import MixingSlotWidget
from ui.customer_collection import CustomerCollectionWidget
from ui.result_dialog import ResultDialog
from ui.effects_widget import EffectsWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.game_manager = GameManager()
        self.mixing_slots: list = []
        self.ingredient_widgets: list = []
        
        self._setup_ui()
        self._connect_signals()
        self._update_game_state()
    
    def _setup_ui(self):
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {COLORS['bg_dark']};
            }}
            QWidget {{
                color: {COLORS['text']};
            }}
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                background-color: {COLORS['bg_medium']};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {COLORS['accent']};
                border-radius: 4px;
                min-height: 20px;
            }}
            QPushButton {{
                background-color: {COLORS['accent']};
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
                color: white;
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_light']};
            }}
            QPushButton:pressed {{
                background-color: {COLORS['accent']};
            }}
            QPushButton:disabled {{
                background-color: {COLORS['text_dim']};
            }}
            QLabel {{
                color: {COLORS['text']};
            }}
            QFrame {{
                border-radius: 12px;
            }}
        """)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self._create_header(main_layout)
        
        content_splitter = QSplitter(Qt.Horizontal)
        
        left_panel = self._create_ingredients_panel()
        content_splitter.addWidget(left_panel)
        
        middle_panel = self._create_mixing_panel()
        content_splitter.addWidget(middle_panel)
        
        right_panel = self._create_right_panel()
        content_splitter.addWidget(right_panel)
        
        content_splitter.setSizes([300, 500, 400])
        
        main_layout.addWidget(content_splitter)
        
        self.effects_widget = EffectsWidget(self)
        self.effects_widget.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.effects_widget.raise_()
    
    def _create_header(self, parent_layout):
        header_frame = QFrame()
        header_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-bottom: 2px solid {COLORS['accent']};
                border-radius: 0;
            }}
        """)
        header_frame.setFixedHeight(70)
        
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        title_label = QLabel("🫧 香水调配师")
        title_label.setStyleSheet(f"""
            QLabel {{
                font-size: 24px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        stats_frame = QFrame()
        stats_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border-radius: 8px;
            }}
        """)
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(15, 8, 15, 8)
        stats_layout.setSpacing(20)
        
        self.score_label = QLabel("分数: 0")
        self.score_label.setStyleSheet(f"font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(self.score_label)
        
        self.perfumes_label = QLabel("香水: 0")
        self.perfumes_label.setStyleSheet(f"font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(self.perfumes_label)
        
        self.customers_label = QLabel("顾客: 0/8")
        self.customers_label.setStyleSheet(f"font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(self.customers_label)
        
        header_layout.addWidget(stats_frame)
        
        header_layout.addSpacing(15)
        
        reset_btn = QPushButton("🔄 重置")
        reset_btn.setFixedWidth(100)
        reset_btn.clicked.connect(self._on_reset_clicked)
        header_layout.addWidget(reset_btn)
        
        parent_layout.addWidget(header_frame)
    
    def _create_ingredients_panel(self):
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-radius: 12px;
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        title_label = QLabel("🧪 香料库存")
        title_label.setStyleSheet(f"""
            font-size: 18px;
            font-weight: bold;
            color: {COLORS['accent_light']};
        """)
        layout.addWidget(title_label)
        
        hint_label = QLabel("拖拽香料到混合槽进行调配")
        hint_label.setStyleSheet(f"""
            font-size: 12px;
            color: {COLORS['text_dim']};
        """)
        layout.addWidget(hint_label)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 5, 0)
        scroll_layout.setSpacing(10)
        
        ingredients = self.game_manager.get_all_ingredients()
        for ingredient in ingredients:
            widget = IngredientWidget(ingredient)
            widget.ingredient_clicked.connect(self._on_ingredient_clicked)
            self.ingredient_widgets.append(widget)
            scroll_layout.addWidget(widget)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        
        layout.addWidget(scroll, stretch=1)
        
        return panel
    
    def _create_mixing_panel(self):
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border-radius: 12px;
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        title_label = QLabel("⚗️ 调配台")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            color: {COLORS['accent_light']};
        """)
        layout.addWidget(title_label)
        
        description_label = QLabel("将香料拖入下方槽位，点击「调配」按钮制作香水")
        description_label.setAlignment(Qt.AlignCenter)
        description_label.setStyleSheet(f"""
            font-size: 14px;
            color: {COLORS['text_dim']};
        """)
        layout.addWidget(description_label)
        
        slots_frame = QFrame()
        slots_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-radius: 16px;
                padding: 20px;
            }}
        """)
        
        slots_layout = QHBoxLayout(slots_frame)
        slots_layout.setSpacing(15)
        
        for i in range(MAX_MIX_SLOTS):
            slot = MixingSlotWidget(i)
            slot.slot_clicked.connect(self._on_slot_clicked)
            slot.slot_dropped.connect(self._on_slot_dropped)
            self.mixing_slots.append(slot)
            slots_layout.addWidget(slot)
        
        layout.addWidget(slots_frame)
        
        self.perfume_preview = self._create_perfume_preview()
        layout.addWidget(self.perfume_preview)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        
        self.clear_btn = QPushButton("🗑️ 清空槽位")
        self.clear_btn.clicked.connect(self._on_clear_clicked)
        buttons_layout.addWidget(self.clear_btn)
        
        buttons_layout.addStretch()
        
        self.mix_btn = QPushButton("✨ 调配香水")
        self.mix_btn.setMinimumWidth(150)
        self.mix_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['success']};
                font-size: 16px;
                padding: 15px 30px;
            }}
            QPushButton:hover {{
                background-color: #22c55e;
            }}
            QPushButton:disabled {{
                background-color: {COLORS['text_dim']};
            }}
        """)
        self.mix_btn.clicked.connect(self._on_mix_clicked)
        buttons_layout.addWidget(self.mix_btn)
        
        layout.addLayout(buttons_layout)
        
        return panel
    
    def _create_perfume_preview(self):
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-radius: 16px;
            }}
        """)
        frame.setMinimumHeight(120)
        
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(20)
        
        self.preview_bottle = QLabel()
        self.preview_bottle.setFixedSize(80, 90)
        self.preview_bottle.setStyleSheet(f"""
            QLabel {{
                background-color: #333333;
                border: 3px solid {COLORS['accent']};
                border-radius: 10px;
            }}
        """)
        self.preview_bottle.setAlignment(Qt.AlignCenter)
        self.preview_bottle.setText("🫙")
        self.preview_bottle.setStyleSheet(self.preview_bottle.styleSheet() + """
            QLabel { font-size: 40px; }
        """)
        layout.addWidget(self.preview_bottle)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        preview_title = QLabel("调配预览")
        preview_title.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {COLORS['accent_light']};
        """)
        info_layout.addWidget(preview_title)
        
        self.preview_ingredients = QLabel("当前香料: 无")
        self.preview_ingredients.setStyleSheet(f"""
            font-size: 13px;
            color: {COLORS['text_dim']};
        """)
        info_layout.addWidget(self.preview_ingredients)
        
        self.preview_hint = QLabel("添加香料后可以预览调配效果")
        self.preview_hint.setStyleSheet(f"""
            font-size: 12px;
            color: {COLORS['text_dim']};
        """)
        info_layout.addWidget(self.preview_hint)
        
        info_layout.addStretch()
        
        layout.addLayout(info_layout, stretch=1)
        
        return frame
    
    def _create_right_panel(self):
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-radius: 12px;
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        tab_buttons_layout = QHBoxLayout()
        tab_buttons_layout.setContentsMargins(15, 10, 15, 0)
        tab_buttons_layout.setSpacing(5)
        
        self.recipes_tab_btn = QPushButton("📖 配方")
        self.recipes_tab_btn.setCheckable(True)
        self.recipes_tab_btn.setChecked(True)
        self.recipes_tab_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 2px solid {COLORS['accent']};
                padding: 8px 16px;
                font-size: 13px;
            }}
            QPushButton:checked {{
                background-color: {COLORS['accent']};
            }}
        """)
        self.recipes_tab_btn.clicked.connect(lambda: self._switch_tab(0))
        tab_buttons_layout.addWidget(self.recipes_tab_btn)
        
        self.customers_tab_btn = QPushButton("👥 顾客")
        self.customers_tab_btn.setCheckable(True)
        self.customers_tab_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 2px solid {COLORS['accent']};
                padding: 8px 16px;
                font-size: 13px;
            }}
            QPushButton:checked {{
                background-color: {COLORS['accent']};
            }}
        """)
        self.customers_tab_btn.clicked.connect(lambda: self._switch_tab(1))
        tab_buttons_layout.addWidget(self.customers_tab_btn)
        
        tab_buttons_layout.addStretch()
        
        layout.addLayout(tab_buttons_layout)
        
        self.stacked_widget = QStackedWidget()
        
        recipes_widget = self._create_recipes_panel()
        self.stacked_widget.addWidget(recipes_widget)
        
        self.customer_collection = CustomerCollectionWidget(self.game_manager)
        self.stacked_widget.addWidget(self.customer_collection)
        
        layout.addWidget(self.stacked_widget, stretch=1)
        
        return panel
    
    def _create_recipes_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 10, 15, 15)
        layout.setSpacing(10)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 5, 0)
        scroll_layout.setSpacing(10)
        
        recipes = self.game_manager.get_all_recipes()
        for recipe in recipes:
            recipe_frame = self._create_recipe_card(recipe)
            scroll_layout.addWidget(recipe_frame)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        
        layout.addWidget(scroll)
        
        return panel
    
    def _create_recipe_card(self, recipe):
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border-left: 4px solid {recipe.color};
                border-radius: 8px;
                padding: 10px;
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(5)
        
        name_label = QLabel(recipe.name)
        name_label.setStyleSheet(f"""
            font-size: 14px;
            font-weight: bold;
        """)
        layout.addWidget(name_label)
        
        desc_label = QLabel(recipe.description)
        desc_label.setStyleSheet(f"""
            font-size: 11px;
            color: {COLORS['text_dim']};
        """)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        ingredients_text = "需要: "
        ingredients_list = []
        for ing_id, count in recipe.ingredients.items():
            ing = self.game_manager.get_ingredient(ing_id)
            if ing:
                ingredients_list.append(f"{ing.name} x{count}")
        ingredients_text += ", ".join(ingredients_list)
        
        ingredients_label = QLabel(ingredients_text)
        ingredients_label.setStyleSheet(f"""
            font-size: 11px;
            color: {COLORS['warning']};
        """)
        layout.addWidget(ingredients_label)
        
        score_label = QLabel(f"分数: {recipe.score}")
        score_label.setStyleSheet(f"""
            font-size: 11px;
            color: {COLORS['success']};
        """)
        layout.addWidget(score_label)
        
        return frame
    
    def _connect_signals(self):
        pass
    
    def _switch_tab(self, index):
        self.stacked_widget.setCurrentIndex(index)
        self.recipes_tab_btn.setChecked(index == 0)
        self.customers_tab_btn.setChecked(index == 1)
    
    def _on_ingredient_clicked(self, ingredient_id):
        for i, slot in enumerate(self.mixing_slots):
            if slot.ingredient_id is None:
                if self.game_manager.add_to_slot(ingredient_id, i):
                    slot.set_ingredient(self.game_manager.get_ingredient(ingredient_id))
                    self._update_game_state()
                break
    
    def _on_slot_clicked(self, slot_index):
        slot = self.mixing_slots[slot_index]
        if slot.ingredient_id:
            self.game_manager.remove_from_slot(slot_index)
            slot.clear_ingredient()
            self._update_game_state()
    
    def _on_slot_dropped(self, slot_index, ingredient_id):
        slot = self.mixing_slots[slot_index]
        if slot.ingredient_id is None:
            if self.game_manager.add_to_slot(ingredient_id, slot_index):
                slot.set_ingredient(self.game_manager.get_ingredient(ingredient_id))
                self._update_game_state()
    
    def _on_clear_clicked(self):
        self.game_manager.clear_mixing_slots()
        for slot in self.mixing_slots:
            slot.clear_ingredient()
        self._update_game_state()
    
    def _on_mix_clicked(self):
        current_ingredients = self.game_manager.get_mixing_ingredients()
        if not current_ingredients:
            QMessageBox.information(self, "提示", "请先添加香料到混合槽！")
            return
        
        self.effects_widget.show_mixing_effect()
        
        QTimer.singleShot(1500, self._do_mix)
    
    def _do_mix(self):
        result = self.game_manager.mix_perfume()
        
        for slot in self.mixing_slots:
            slot.clear_ingredient()
        
        self._update_game_state()
        
        if result:
            self.effects_widget.show_success_effect(result.color)
            
            dialog = ResultDialog(result, self)
            dialog.exec_()
            
            self.customer_collection.refresh()
    
    def _on_reset_clicked(self):
        reply = QMessageBox.question(
            self, "确认重置",
            "确定要重置游戏吗？所有进度将丢失！",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.game_manager.reset_game()
            for widget in self.ingredient_widgets:
                widget.update_count()
            for slot in self.mixing_slots:
                slot.clear_ingredient()
            self.customer_collection.refresh()
            self._update_game_state()
    
    def _update_game_state(self):
        game_state = self.game_manager.get_game_state()
        
        self.score_label.setText(f"分数: {game_state['score']}")
        self.perfumes_label.setText(f"香水: {game_state['perfumes_made']}")
        
        unlocked_count = len(game_state['unlocked_customers'])
        total_customers = len(self.game_manager.get_all_customers())
        self.customers_label.setText(f"顾客: {unlocked_count}/{total_customers}")
        
        current_ingredients = self.game_manager.get_mixing_ingredients()
        if current_ingredients:
            ingredients_list = []
            for ing_id, count in current_ingredients.items():
                ing = self.game_manager.get_ingredient(ing_id)
                if ing:
                    ingredients_list.append(f"{ing.name} x{count}")
            self.preview_ingredients.setText(f"当前香料: {', '.join(ingredients_list)}")
            self.preview_hint.setText("点击「调配香水」按钮制作香水")
            self.mix_btn.setEnabled(True)
        else:
            self.preview_ingredients.setText("当前香料: 无")
            self.preview_hint.setText("添加香料后可以预览调配效果")
            self.mix_btn.setEnabled(False)
        
        for widget in self.ingredient_widgets:
            widget.update_count()
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'effects_widget'):
            self.effects_widget.resize(self.size())
    
    def showEvent(self, event):
        super().showEvent(event)
        if hasattr(self, 'effects_widget'):
            self.effects_widget.resize(self.size())
