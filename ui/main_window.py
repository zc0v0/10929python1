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
                background-color: {COLORS['bg_light']};
                width: 10px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {COLORS['accent']};
                border-radius: 5px;
                min-height: 30px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QPushButton {{
                background-color: {COLORS['accent']};
                border: none;
                border-radius: 12px;
                padding: 16px 32px;
                font-size: 17px;
                font-weight: bold;
                color: {COLORS['bg_dark']};
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_light']};
            }}
            QPushButton:pressed {{
                background-color: {COLORS['accent']};
            }}
            QPushButton:disabled {{
                background-color: {COLORS['text_dim']};
                color: {COLORS['bg_medium']};
            }}
            QLabel {{
                color: {COLORS['text']};
            }}
            QFrame {{
                border-radius: 16px;
            }}
        """)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 15, 20, 20)
        main_layout.setSpacing(15)
        
        self._create_header(main_layout)
        
        content_splitter = QSplitter(Qt.Horizontal)
        content_splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background-color: {COLORS['bg_light']};
                width: 3px;
                margin: 10px;
                border-radius: 2px;
            }}
        """)
        
        left_panel = self._create_ingredients_panel()
        content_splitter.addWidget(left_panel)
        
        middle_panel = self._create_mixing_panel()
        content_splitter.addWidget(middle_panel)
        
        right_panel = self._create_right_panel()
        content_splitter.addWidget(right_panel)
        
        content_splitter.setSizes([380, 550, 420])
        
        main_layout.addWidget(content_splitter, stretch=1)
        
        self.effects_widget = EffectsWidget(self)
        self.effects_widget.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.effects_widget.raise_()
    
    def _create_header(self, parent_layout):
        header_frame = QFrame()
        header_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-radius: 12px;
            }}
        """)
        header_frame.setFixedHeight(80)
        
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(25, 12, 25, 12)
        
        title_icon = QLabel("🫧")
        title_icon.setStyleSheet("font-size: 38px;")
        header_layout.addWidget(title_icon)
        
        title_label = QLabel("香水调配师")
        title_label.setStyleSheet(f"""
            QLabel {{
                font-size: 30px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addSpacing(30)
        
        subtitle = QLabel("香氛艺术工作室")
        subtitle.setStyleSheet(f"""
            QLabel {{
                font-size: 16px;
                color: {COLORS['text_dim']};
            }}
        """)
        header_layout.addWidget(subtitle)
        
        header_layout.addStretch()
        
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(30)
        
        score_widget = self._create_stat_widget("⭐ 分数", "score")
        stats_layout.addWidget(score_widget)
        
        perfumes_widget = self._create_stat_widget("🧴 香水", "perfumes")
        stats_layout.addWidget(perfumes_widget)
        
        customers_widget = self._create_stat_widget("👥 顾客", "customers")
        stats_layout.addWidget(customers_widget)
        
        header_layout.addLayout(stats_layout)
        
        header_layout.addSpacing(25)
        
        reset_btn = QPushButton("🔄 重置")
        reset_btn.setFixedWidth(120)
        reset_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['bg_light']};
                color: {COLORS['text']};
                border: 1px solid {COLORS['border_subtle']};
                font-size: 15px;
                padding: 12px 22px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_rose']};
                border-color: {COLORS['accent_rose']};
            }}
        """)
        reset_btn.clicked.connect(self._on_reset_clicked)
        header_layout.addWidget(reset_btn)
        
        parent_layout.addWidget(header_frame)
    
    def _create_stat_widget(self, title: str, stat_type: str):
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border-radius: 10px;
                padding: 5px;
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 10, 18, 10)
        layout.setSpacing(4)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            QLabel {{
                font-size: 13px;
                color: {COLORS['text_dim']};
            }}
        """)
        layout.addWidget(title_label)
        
        value_label = QLabel("0")
        value_label.setStyleSheet(f"""
            QLabel {{
                font-size: 22px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        layout.addWidget(value_label)
        
        if stat_type == "score":
            self.score_label = value_label
        elif stat_type == "perfumes":
            self.perfumes_label = value_label
        elif stat_type == "customers":
            self.customers_label = value_label
        
        return frame
    
    def _create_ingredients_panel(self):
        panel = QWidget()
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)
        
        title_icon = QLabel("🧪")
        title_icon.setStyleSheet("font-size: 26px;")
        header_layout.addWidget(title_icon)
        
        title_label = QLabel("香料库存")
        title_label.setStyleSheet(f"""
            QLabel {{
                font-size: 22px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        hint_label = QLabel("✨ 点击或拖拽香料到调配台")
        hint_label.setStyleSheet(f"""
            QLabel {{
                font-size: 15px;
                color: {COLORS['text_dim']};
                padding-left: 5px;
            }}
        """)
        layout.addWidget(hint_label)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet(f"background-color: {COLORS['bg_medium']};")
        
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(10, 10, 10, 10)
        scroll_layout.setSpacing(12)
        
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
                background-color: {COLORS['bg_medium']};
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        title_layout = QHBoxLayout()
        title_layout.setSpacing(10)
        title_layout.setAlignment(Qt.AlignCenter)
        
        title_icon = QLabel("⚗️")
        title_icon.setStyleSheet("font-size: 34px;")
        title_layout.addWidget(title_icon)
        
        title_label = QLabel("调配台")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(f"""
            QLabel {{
                font-size: 28px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        title_layout.addWidget(title_label)
        
        layout.addLayout(title_layout)
        
        description_label = QLabel("将香料拖入下方槽位，创造属于你的独特香氛")
        description_label.setAlignment(Qt.AlignCenter)
        description_label.setStyleSheet(f"""
            QLabel {{
                font-size: 16px;
                color: {COLORS['text_dim']};
            }}
        """)
        layout.addWidget(description_label)
        
        slots_container = QFrame()
        slots_container.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_light']};
                border-radius: 20px;
            }}
        """)
        
        slots_layout = QHBoxLayout(slots_container)
        slots_layout.setContentsMargins(20, 20, 20, 20)
        slots_layout.setSpacing(20)
        
        for i in range(MAX_MIX_SLOTS):
            slot = MixingSlotWidget(i)
            slot.slot_clicked.connect(self._on_slot_clicked)
            slot.slot_dropped.connect(self._on_slot_dropped)
            self.mixing_slots.append(slot)
            slots_layout.addWidget(slot)
        
        layout.addWidget(slots_container)
        
        self.perfume_preview = self._create_perfume_preview()
        layout.addWidget(self.perfume_preview)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)
        
        self.clear_btn = QPushButton("🗑️  清空槽位")
        self.clear_btn.setMinimumWidth(150)
        self.clear_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['bg_light']};
                color: {COLORS['text']};
                border: 2px solid {COLORS['border_subtle']};
                font-size: 17px;
                padding: 16px 28px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_rose']};
                border-color: {COLORS['accent_rose']};
                color: {COLORS['bg_dark']};
            }}
        """)
        self.clear_btn.clicked.connect(self._on_clear_clicked)
        buttons_layout.addWidget(self.clear_btn)
        
        buttons_layout.addStretch()
        
        self.mix_btn = QPushButton("✨  调配香水")
        self.mix_btn.setMinimumWidth(190)
        self.mix_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['success']};
                color: {COLORS['bg_dark']};
                font-size: 19px;
                font-weight: bold;
                padding: 18px 40px;
                border-radius: 14px;
            }}
            QPushButton:hover {{
                background-color: #b8d4a8;
            }}
            QPushButton:disabled {{
                background-color: {COLORS['text_dim']};
                color: {COLORS['bg_medium']};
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
                background-color: {COLORS['bg_light']};
                border-radius: 16px;
            }}
        """)
        frame.setMinimumHeight(140)
        
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(25, 18, 25, 18)
        layout.setSpacing(25)
        
        self.preview_bottle = QLabel()
        self.preview_bottle.setFixedSize(90, 100)
        self.preview_bottle.setAlignment(Qt.AlignCenter)
        self.preview_bottle.setText("🫙")
        self.preview_bottle.setStyleSheet(f"""
            QLabel {{
                background-color: {COLORS['bg_medium']};
                border: 2px solid {COLORS['accent']};
                border-radius: 12px;
                font-size: 45px;
            }}
        """)
        layout.addWidget(self.preview_bottle)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)
        
        preview_title = QLabel("🎨 调配预览")
        preview_title.setStyleSheet(f"""
            QLabel {{
                font-size: 20px;
                font-weight: bold;
                color: {COLORS['accent_light']};
            }}
        """)
        info_layout.addWidget(preview_title)
        
        self.preview_ingredients = QLabel("当前香料: 无")
        self.preview_ingredients.setStyleSheet(f"""
            QLabel {{
                font-size: 16px;
                color: {COLORS['text_dim']};
            }}
        """)
        info_layout.addWidget(self.preview_ingredients)
        
        self.preview_hint = QLabel("添加香料后可以预览调配效果")
        self.preview_hint.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                color: {COLORS['text_dim']};
            }}
        """)
        info_layout.addWidget(self.preview_hint)
        
        info_layout.addStretch()
        
        layout.addLayout(info_layout, stretch=1)
        
        return frame
    
    def _create_right_panel(self):
        panel = QWidget()
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        tab_header = QFrame()
        tab_header.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_medium']};
                border-radius: 12px;
            }}
        """)
        tab_header.setFixedHeight(60)
        
        tab_layout = QHBoxLayout(tab_header)
        tab_layout.setContentsMargins(12, 10, 12, 10)
        tab_layout.setSpacing(12)
        
        self.recipes_tab_btn = QPushButton("📖 配方")
        self.recipes_tab_btn.setCheckable(True)
        self.recipes_tab_btn.setChecked(True)
        self.recipes_tab_btn.setCursor(Qt.PointingHandCursor)
        self.recipes_tab_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['text_dim']};
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 17px;
                font-weight: bold;
            }}
            QPushButton:checked {{
                background-color: {COLORS['accent']};
                color: {COLORS['bg_dark']};
            }}
            QPushButton:hover:!checked {{
                background-color: {COLORS['bg_light']};
                color: {COLORS['text']};
            }}
        """)
        self.recipes_tab_btn.clicked.connect(lambda: self._switch_tab(0))
        tab_layout.addWidget(self.recipes_tab_btn)
        
        self.customers_tab_btn = QPushButton("👥 顾客")
        self.customers_tab_btn.setCheckable(True)
        self.customers_tab_btn.setCursor(Qt.PointingHandCursor)
        self.customers_tab_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['text_dim']};
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 17px;
                font-weight: bold;
            }}
            QPushButton:checked {{
                background-color: {COLORS['accent']};
                color: {COLORS['bg_dark']};
            }}
            QPushButton:hover:!checked {{
                background-color: {COLORS['bg_light']};
                color: {COLORS['text']};
            }}
        """)
        self.customers_tab_btn.clicked.connect(lambda: self._switch_tab(1))
        tab_layout.addWidget(self.customers_tab_btn)
        
        tab_layout.addStretch()
        
        layout.addWidget(tab_header)
        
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
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(12)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(8, 8, 8, 8)
        scroll_layout.setSpacing(12)
        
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
                background-color: {COLORS['bg_medium']};
                border-left: 5px solid {recipe.color};
                border-radius: 12px;
            }}
        """)
        frame.setCursor(Qt.PointingHandCursor)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(10)
        
        name_layout = QHBoxLayout()
        name_layout.setSpacing(10)
        
        name_label = QLabel(recipe.name)
        name_label.setStyleSheet(f"""
            QLabel {{
                font-size: 18px;
                font-weight: bold;
                color: {COLORS['text']};
            }}
        """)
        name_layout.addWidget(name_label)
        
        name_layout.addStretch()
        
        score_label = QLabel(f"⭐ {recipe.score}分")
        score_label.setStyleSheet(f"""
            QLabel {{
                font-size: 15px;
                font-weight: bold;
                color: {COLORS['warning']};
                background-color: {COLORS['bg_light']};
                padding: 5px 12px;
                border-radius: 6px;
            }}
        """)
        name_layout.addWidget(score_label)
        
        layout.addLayout(name_layout)
        
        desc_label = QLabel(recipe.description)
        desc_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                color: {COLORS['text_dim']};
            }}
        """)
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        ingredients_text = "📝 配方: "
        ingredients_list = []
        for ing_id, count in recipe.ingredients.items():
            ing = self.game_manager.get_ingredient(ing_id)
            if ing:
                ingredients_list.append(f"{ing.name} ×{count}")
        ingredients_text += "  +  ".join(ingredients_list)
        
        ingredients_label = QLabel(ingredients_text)
        ingredients_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                color: {COLORS['accent_light']};
                background-color: {COLORS['bg_light']};
                padding: 10px 14px;
                border-radius: 8px;
            }}
        """)
        ingredients_label.setWordWrap(True)
        layout.addWidget(ingredients_label)
        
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
        
        self.score_label.setText(str(game_state['score']))
        self.perfumes_label.setText(str(game_state['perfumes_made']))
        
        unlocked_count = len(game_state['unlocked_customers'])
        total_customers = len(self.game_manager.get_all_customers())
        self.customers_label.setText(f"{unlocked_count}/{total_customers}")
        
        current_ingredients = self.game_manager.get_mixing_ingredients()
        if current_ingredients:
            ingredients_list = []
            for ing_id, count in current_ingredients.items():
                ing = self.game_manager.get_ingredient(ing_id)
                if ing:
                    ingredients_list.append(f"{ing.name} ×{count}")
            self.preview_ingredients.setText(f"当前香料: {',  '.join(ingredients_list)}")
            self.preview_hint.setText("点击「调配香水」按钮创造你的香氛 ✨")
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
