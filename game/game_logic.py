#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from typing import Dict, List, Optional, Tuple
from config.settings import (
    INGREDIENTS, RECIPES, CUSTOMERS,
    INITIAL_INGREDIENT_COUNT, MAX_MIX_SLOTS,
    SCORE_PERFECT, SCORE_GOOD, SCORE_OK
)


class Ingredient:
    def __init__(self, ingredient_id: str, name: str, color: str, 
                 rarity: str, description: str):
        self.id = ingredient_id
        self.name = name
        self.color = color
        self.rarity = rarity
        self.description = description
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "color": self.color,
            "rarity": self.rarity,
            "description": self.description
        }


class Recipe:
    def __init__(self, recipe_id: str, name: str, description: str,
                 ingredients: Dict[str, int], score: int, customer: str, color: str):
        self.id = recipe_id
        self.name = name
        self.description = description
        self.ingredients = ingredients
        self.score = score
        self.customer_id = customer
        self.color = color
    
    def matches(self, current_ingredients: Dict[str, int]) -> Tuple[bool, float]:
        if not current_ingredients:
            return False, 0.0
        
        recipe_total = sum(self.ingredients.values())
        current_total = sum(current_ingredients.values())
        
        matched_count = 0
        extra_penalty = 0
        
        for ing_id, required_count in self.ingredients.items():
            if ing_id in current_ingredients:
                actual_count = current_ingredients[ing_id]
                if actual_count >= required_count:
                    matched_count += required_count
                else:
                    matched_count += actual_count
            else:
                pass
        
        for ing_id, actual_count in current_ingredients.items():
            if ing_id not in self.ingredients:
                extra_penalty += actual_count
        
        match_ratio = matched_count / recipe_total if recipe_total > 0 else 0
        extra_ratio = extra_penalty / max(current_total, 1)
        
        final_match = match_ratio * (1 - extra_ratio * 0.5)
        
        return final_match >= 0.7, final_match
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "ingredients": self.ingredients,
            "score": self.score,
            "customer": self.customer_id,
            "color": self.color
        }


class Customer:
    def __init__(self, customer_id: str, name: str, title: str,
                 description: str, personality: str, preferred_scent: str,
                 dialogue: str, unlock_score: int, icon: str):
        self.id = customer_id
        self.name = name
        self.title = title
        self.description = description
        self.personality = personality
        self.preferred_scent = preferred_scent
        self.dialogue = dialogue
        self.unlock_score = unlock_score
        self.icon = icon
        self.unlocked = False
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "title": self.title,
            "description": self.description,
            "personality": self.personality,
            "preferred_scent": self.preferred_scent,
            "dialogue": self.dialogue,
            "unlock_score": self.unlock_score,
            "icon": self.icon,
            "unlocked": self.unlocked
        }


class PerfumeResult:
    def __init__(self, name: str, description: str, score: int,
                 color: str, matched_recipe: Optional[Recipe] = None,
                 unlocked_customer: Optional[Customer] = None):
        self.name = name
        self.description = description
        self.score = score
        self.color = color
        self.matched_recipe = matched_recipe
        self.unlocked_customer = unlocked_customer
        self.grade = self._calculate_grade()
    
    def _calculate_grade(self) -> str:
        if self.score >= SCORE_PERFECT:
            return "完美"
        elif self.score >= SCORE_GOOD:
            return "优秀"
        elif self.score >= SCORE_OK:
            return "良好"
        else:
            return "一般"
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "score": self.score,
            "color": self.color,
            "grade": self.grade,
            "matched_recipe": self.matched_recipe.to_dict() if self.matched_recipe else None,
            "unlocked_customer": self.unlocked_customer.to_dict() if self.unlocked_customer else None
        }


class GameManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        self.ingredients: Dict[str, Ingredient] = {}
        self.recipes: Dict[str, Recipe] = {}
        self.customers: Dict[str, Customer] = {}
        self.inventory: Dict[str, int] = {}
        self.mixing_slots: List[Optional[str]] = [None] * MAX_MIX_SLOTS
        self.score: int = 0
        self.perfumes_made: int = 0
        self._initialized = True
        
        self._load_data()
        self._init_inventory()
    
    def _load_data(self):
        for ing_data in INGREDIENTS:
            self.ingredients[ing_data["id"]] = Ingredient(
                ingredient_id=ing_data["id"],
                name=ing_data["name"],
                color=ing_data["color"],
                rarity=ing_data["rarity"],
                description=ing_data["description"]
            )
        
        for recipe_data in RECIPES:
            self.recipes[recipe_data["id"]] = Recipe(
                recipe_id=recipe_data["id"],
                name=recipe_data["name"],
                description=recipe_data["description"],
                ingredients=recipe_data["ingredients"],
                score=recipe_data["score"],
                customer=recipe_data["customer"],
                color=recipe_data["color"]
            )
        
        for cust_data in CUSTOMERS:
            self.customers[cust_data["id"]] = Customer(
                customer_id=cust_data["id"],
                name=cust_data["name"],
                title=cust_data["title"],
                description=cust_data["description"],
                personality=cust_data["personality"],
                preferred_scent=cust_data["preferred_scent"],
                dialogue=cust_data["dialogue"],
                unlock_score=cust_data["unlock_score"],
                icon=cust_data["icon"]
            )
    
    def _init_inventory(self):
        for ing_id in self.ingredients:
            self.inventory[ing_id] = INITIAL_INGREDIENT_COUNT
    
    def get_ingredient(self, ing_id: str) -> Optional[Ingredient]:
        return self.ingredients.get(ing_id)
    
    def get_all_ingredients(self) -> List[Ingredient]:
        return list(self.ingredients.values())
    
    def get_recipe(self, recipe_id: str) -> Optional[Recipe]:
        return self.recipes.get(recipe_id)
    
    def get_all_recipes(self) -> List[Recipe]:
        return list(self.recipes.values())
    
    def get_customer(self, customer_id: str) -> Optional[Customer]:
        return self.customers.get(customer_id)
    
    def get_all_customers(self) -> List[Customer]:
        return list(self.customers.values())
    
    def get_unlocked_customers(self) -> List[Customer]:
        return [c for c in self.customers.values() if c.unlocked]
    
    def add_to_slot(self, ing_id: str, slot_index: int) -> bool:
        if slot_index < 0 or slot_index >= MAX_MIX_SLOTS:
            return False
        if self.inventory.get(ing_id, 0) <= 0:
            return False
        if self.mixing_slots[slot_index] is not None:
            return False
        
        self.mixing_slots[slot_index] = ing_id
        self.inventory[ing_id] -= 1
        return True
    
    def remove_from_slot(self, slot_index: int) -> Optional[str]:
        if slot_index < 0 or slot_index >= MAX_MIX_SLOTS:
            return None
        
        ing_id = self.mixing_slots[slot_index]
        if ing_id:
            self.inventory[ing_id] += 1
            self.mixing_slots[slot_index] = None
        return ing_id
    
    def get_mixing_ingredients(self) -> Dict[str, int]:
        ingredients_count: Dict[str, int] = {}
        for ing_id in self.mixing_slots:
            if ing_id:
                ingredients_count[ing_id] = ingredients_count.get(ing_id, 0) + 1
        return ingredients_count
    
    def mix_perfume(self) -> Optional[PerfumeResult]:
        current_ingredients = self.get_mixing_ingredients()
        if not current_ingredients:
            return None
        
        best_match: Optional[Recipe] = None
        best_ratio = 0.0
        
        for recipe in self.recipes.values():
            matched, ratio = recipe.matches(current_ingredients)
            if ratio > best_ratio:
                best_ratio = ratio
                if matched:
                    best_match = recipe
        
        if best_match:
            final_score = int(best_match.score * best_ratio)
            customer = self.customers.get(best_match.customer_id)
            
            unlocked_customer = None
            if customer and not customer.unlocked and final_score >= customer.unlock_score:
                customer.unlocked = True
                unlocked_customer = customer
            
            self.mixing_slots = [None] * MAX_MIX_SLOTS
            self.score += final_score
            self.perfumes_made += 1
            
            return PerfumeResult(
                name=best_match.name,
                description=best_match.description,
                score=final_score,
                color=best_match.color,
                matched_recipe=best_match,
                unlocked_customer=unlocked_customer
            )
        else:
            color = self._calculate_mixed_color(current_ingredients)
            base_score = int(50 + best_ratio * 30)
            
            self.mixing_slots = [None] * MAX_MIX_SLOTS
            self.score += base_score
            self.perfumes_made += 1
            
            return PerfumeResult(
                name="神秘香水",
                description="一种独特的混合香气，虽然没有匹配的配方，但依然有其独特之处。",
                score=base_score,
                color=color,
                matched_recipe=None,
                unlocked_customer=None
            )
    
    def _calculate_mixed_color(self, ingredients: Dict[str, int]) -> str:
        if not ingredients:
            return "#CCCCCC"
        
        total_r = 0
        total_g = 0
        total_b = 0
        total_count = sum(ingredients.values())
        
        for ing_id, count in ingredients.items():
            ing = self.ingredients.get(ing_id)
            if ing:
                hex_color = ing.color.lstrip('#')
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                total_r += r * count
                total_g += g * count
                total_b += b * count
        
        avg_r = int(total_r / total_count)
        avg_g = int(total_g / total_count)
        avg_b = int(total_b / total_count)
        
        return f"#{avg_r:02x}{avg_g:02x}{avg_b:02x}"
    
    def clear_mixing_slots(self):
        for i in range(MAX_MIX_SLOTS):
            self.remove_from_slot(i)
    
    def refill_inventory(self):
        for ing_id in self.ingredients:
            self.inventory[ing_id] = INITIAL_INGREDIENT_COUNT
    
    def get_game_state(self) -> Dict:
        return {
            "score": self.score,
            "perfumes_made": self.perfumes_made,
            "inventory": self.inventory.copy(),
            "mixing_slots": self.mixing_slots.copy(),
            "unlocked_customers": [c.id for c in self.customers.values() if c.unlocked]
        }
    
    def reset_game(self):
        self.score = 0
        self.perfumes_made = 0
        self.mixing_slots = [None] * MAX_MIX_SLOTS
        for customer in self.customers.values():
            customer.unlocked = False
        self.refill_inventory()
