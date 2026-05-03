#!/usr/bin/env python3
# -*- coding: utf-8 -*-

APP_NAME = "香水调配师"
WINDOW_WIDTH = 1600
WINDOW_HEIGHT = 1050

# 香料配置
INGREDIENTS = [
    {"id": "oud", "name": "沉香", "color": "#8B4513", "rarity": "rare", "description": "深沉神秘的木质香气"},
    {"id": "frankincense", "name": "乳香", "color": "#F5F5DC", "rarity": "uncommon", "description": "温暖空灵的树脂香气"},
    {"id": "ylang", "name": "依兰", "color": "#FFE4B5", "rarity": "common", "description": "浓郁甜美的花香"},
    {"id": "rose", "name": "玫瑰", "color": "#FF69B4", "rarity": "common", "description": "经典浪漫的花香"},
    {"id": "sandalwood", "name": "檀香", "color": "#D2B48C", "rarity": "uncommon", "description": "温润醇厚的木质香气"},
    {"id": "jasmine", "name": "茉莉", "color": "#F8F8FF", "rarity": "common", "description": "清新淡雅的花香"},
    {"id": "lavender", "name": "薰衣草", "color": "#9370DB", "rarity": "common", "description": "舒缓放松的草本香气"},
    {"id": "vanilla", "name": "香草", "color": "#FFFACD", "rarity": "common", "description": "甜美温暖的香草气息"},
    {"id": "cinnamon", "name": "肉桂", "color": "#D2691E", "rarity": "uncommon", "description": "温暖辛辣的香料气息"},
    {"id": "musk", "name": "麝香", "color": "#BC8F8F", "rarity": "rare", "description": "持久性感的动物香气"},
]

# 配方配置
RECIPES = [
    {
        "id": "oriental_mystery",
        "name": "东方之谜",
        "description": "神秘而迷人的东方调香水",
        "ingredients": {"oud": 2, "frankincense": 1, "sandalwood": 1},
        "score": 85,
        "customer": "sultana",
        "color": "#4A2C2A"
    },
    {
        "id": "romantic_rose",
        "name": "浪漫玫瑰",
        "description": "经典浪漫的花香调香水",
        "ingredients": {"rose": 3, "jasmine": 1},
        "score": 75,
        "customer": "young_lady",
        "color": "#FF69B4"
    },
    {
        "id": "tropical_night",
        "name": "热带之夜",
        "description": "热情奔放的热带花香调",
        "ingredients": {"ylang": 2, "vanilla": 1, "jasmine": 1},
        "score": 80,
        "customer": "adventurer",
        "color": "#FFD700"
    },
    {
        "id": "calm_morning",
        "name": "宁静清晨",
        "description": "清新舒缓的草本调香水",
        "ingredients": {"lavender": 2, "vanilla": 1},
        "score": 70,
        "customer": "healer",
        "color": "#9370DB"
    },
    {
        "id": "spicy_allure",
        "name": "辛辣诱惑",
        "description": "温暖性感的辛香调香水",
        "ingredients": {"cinnamon": 2, "musk": 1, "vanilla": 1},
        "score": 88,
        "customer": "seductress",
        "color": "#D2691E"
    },
    {
        "id": "sacred_wood",
        "name": "神圣之木",
        "description": "庄重神圣的木质调香水",
        "ingredients": {"sandalwood": 2, "frankincense": 2},
        "score": 90,
        "customer": "monk",
        "color": "#8B7355"
    },
    {
        "id": "night_blooming",
        "name": "夜之绽放",
        "description": "神秘而优雅的夜花香调",
        "ingredients": {"jasmine": 2, "ylang": 1, "musk": 1},
        "score": 82,
        "customer": "noble",
        "color": "#E6E6FA"
    },
    {
        "id": "warm_embrace",
        "name": "温暖怀抱",
        "description": "舒适温暖的木质香草调",
        "ingredients": {"vanilla": 2, "sandalwood": 1, "cinnamon": 1},
        "score": 78,
        "customer": "mother",
        "color": "#DEB887"
    }
]

# 顾客图鉴配置
CUSTOMERS = [
    {
        "id": "sultana",
        "name": "苏丹娜",
        "title": "东方公主",
        "description": "来自遥远东方王国的神秘公主，钟爱深沉神秘的香气",
        "personality": "神秘、优雅、高贵",
        "preferred_scent": "东方木质调",
        "dialogue": "这香气...让我想起了故乡的宫殿。",
        "unlock_score": 85,
        "icon": "👸"
    },
    {
        "id": "young_lady",
        "name": "艾丽斯",
        "title": "年轻淑女",
        "description": "纯真烂漫的年轻贵族少女，喜欢浪漫甜美的香气",
        "personality": "纯真、浪漫、活泼",
        "preferred_scent": "花香调",
        "dialogue": "好可爱的味道！就像初恋的感觉呢~",
        "unlock_score": 75,
        "icon": "👧"
    },
    {
        "id": "adventurer",
        "name": "莉莉安",
        "title": "冒险家",
        "description": "周游世界的探险家，热爱热情奔放的热带风情",
        "personality": "热情、勇敢、自由",
        "preferred_scent": "热带花香调",
        "dialogue": "太棒了！这让我想起了南方岛屿的夜晚！",
        "unlock_score": 80,
        "icon": "🏃‍♀️"
    },
    {
        "id": "healer",
        "name": "艾琳",
        "title": "治愈师",
        "description": "温和善良的草药师，偏好舒缓放松的香气",
        "personality": "温和、善良、智慧",
        "preferred_scent": "草本调",
        "dialogue": "这香气...能治愈心灵呢。",
        "unlock_score": 70,
        "icon": "🧕"
    },
    {
        "id": "seductress",
        "name": "维奥拉",
        "title": "神秘舞娘",
        "description": "风情万种的歌舞伎，热爱性感迷人的香气",
        "personality": "性感、神秘、魅惑",
        "preferred_scent": "辛香调",
        "dialogue": "呵呵，这味道让人着迷呢...",
        "unlock_score": 88,
        "icon": "💃"
    },
    {
        "id": "monk",
        "name": "明远",
        "title": "修行者",
        "description": "隐居山林的智者，追求宁静致远的香气",
        "personality": "宁静、智慧、超脱",
        "preferred_scent": "木质调",
        "dialogue": "此香只应天上有，令人心静如水。",
        "unlock_score": 90,
        "icon": "🧘‍♂️"
    },
    {
        "id": "noble",
        "name": "伊莎贝拉",
        "title": "贵族夫人",
        "description": "优雅端庄的贵族夫人，品味高雅",
        "personality": "优雅、端庄、高贵",
        "preferred_scent": "优雅花香调",
        "dialogue": "完美的香气，正适合今晚的晚宴。",
        "unlock_score": 82,
        "icon": "👩‍🎨"
    },
    {
        "id": "mother",
        "name": "玛丽",
        "title": "温柔母亲",
        "description": "慈爱温柔的母亲，喜欢温暖舒适的香气",
        "personality": "慈爱、温暖、包容",
        "preferred_scent": "温暖木质调",
        "dialogue": "好温暖的味道，就像被拥抱一样~",
        "unlock_score": 78,
        "icon": "👩‍👧"
    }
]

# 游戏配置
INITIAL_INGREDIENT_COUNT = 5
MAX_MIX_SLOTS = 4
SCORE_PERFECT = 95
SCORE_GOOD = 80
SCORE_OK = 60

# 颜色配置 - 温暖优雅的香氛主题
COLORS = {
    "bg_dark": "#2d2328",
    "bg_medium": "#3a2f34",
    "bg_light": "#473a40",
    "accent": "#d4a574",
    "accent_light": "#e8c49a",
    "accent_rose": "#c9a0a2",
    "text": "#f5f0e8",
    "text_dim": "#b8a898",
    "success": "#9dc08b",
    "warning": "#e5c07b",
    "error": "#e06c75",
    "card_bg": "#4a3f44",
    "border_subtle": "#5c4d54"
}
