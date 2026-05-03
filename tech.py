from typing import Dict, List, Any, Optional
from config import TECH_CONFIG


class TechManager:
    def __init__(self):
        self.techs: Dict[str, Dict[str, Any]] = {}
        self._initialize_techs()
    
    def _initialize_techs(self):
        for tech_key, tech_config in TECH_CONFIG['techs'].items():
            self.techs[tech_key] = tech_config.copy()
    
    def can_unlock(self, tech_key: str, gold: int) -> tuple[bool, str]:
        if tech_key not in self.techs:
            return False, "科技不存在"
        
        tech = self.techs[tech_key]
        
        if tech.get('unlocked', False):
            return False, "该科技已解锁"
        
        if gold < tech['cost']:
            return False, f"金币不足，需要 {tech['cost']} 金币"
        
        for required_key in tech.get('requires', []):
            if not self.techs.get(required_key, {}).get('unlocked', False):
                required_name = self.techs.get(required_key, {}).get('name', required_key)
                return False, f"需要先解锁: {required_name}"
        
        return True, ""
    
    def unlock_tech(self, tech_key: str, gold: int) -> tuple[bool, str, int]:
        can_unlock, reason = self.can_unlock(tech_key, gold)
        if not can_unlock:
            return False, reason, gold
        
        tech = self.techs[tech_key]
        cost = tech['cost']
        tech['unlocked'] = True
        
        return True, f"解锁了 {tech['name']}！", gold - cost
    
    def is_unlocked(self, tech_key: str) -> bool:
        return self.techs.get(tech_key, {}).get('unlocked', False)
    
    def get_total_revenue_bonus(self) -> float:
        total = 0.0
        for tech_key, tech in self.techs.items():
            if tech.get('unlocked', False) and 'revenue_bonus' in tech:
                total += tech['revenue_bonus']
        return total
    
    def get_total_pollution_reduction(self) -> float:
        total = 0.0
        for tech_key, tech in self.techs.items():
            if tech.get('unlocked', False) and 'pollution_reduction' in tech:
                total += tech['pollution_reduction']
        return min(total, 1.0)
    
    def get_park_range_bonus(self) -> int:
        bonus = 0
        for tech_key, tech in self.techs.items():
            if tech.get('unlocked', False) and 'park_range_bonus' in tech:
                bonus += tech['park_range_bonus']
        return bonus
    
    def get_available_techs(self, gold: int) -> List[Dict[str, Any]]:
        available = []
        for tech_key, tech in self.techs.items():
            can_unlock_flag, _ = self.can_unlock(tech_key, gold)
            available.append({
                'key': tech_key,
                'name': tech['name'],
                'description': tech['description'],
                'cost': tech['cost'],
                'unlocked': tech.get('unlocked', False),
                'can_unlock': can_unlock_flag,
                'requires': tech.get('requires', []),
            })
        return available
    
    def get_tech_info(self, tech_key: str) -> Optional[Dict[str, Any]]:
        if tech_key not in self.techs:
            return None
        tech = self.techs[tech_key]
        return {
            'key': tech_key,
            'name': tech['name'],
            'description': tech['description'],
            'cost': tech['cost'],
            'unlocked': tech.get('unlocked', False),
            'requires': tech.get('requires', []),
        }
