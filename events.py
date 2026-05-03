import random
from typing import Optional, Dict, Any
from config import EVENT_CONFIG


class EventManager:
    def __init__(self):
        self.current_event: Optional[str] = None
        self.event_remaining_time: int = 0
        self.next_event_timer: int = 0
        self._set_next_event_timer()
    
    def _set_next_event_timer(self):
        min_interval = EVENT_CONFIG['min_interval_seconds']
        max_interval = EVENT_CONFIG['max_interval_seconds']
        self.next_event_timer = random.randint(min_interval, max_interval)
    
    def tick(self) -> Optional[Dict[str, Any]]:
        event_result = None
        
        if self.current_event:
            self.event_remaining_time -= 1
            if self.event_remaining_time <= 0:
                self.current_event = None
                self._set_next_event_timer()
        else:
            self.next_event_timer -= 1
            if self.next_event_timer <= 0:
                event_result = self._trigger_random_event()
        
        return event_result
    
    def _trigger_random_event(self) -> Dict[str, Any]:
        events = list(EVENT_CONFIG['events'].keys())
        event_key = random.choice(events)
        event_config = EVENT_CONFIG['events'][event_key]
        
        self.current_event = event_key
        self.event_remaining_time = event_config['duration']
        
        return {
            'key': event_key,
            'name': event_config['name'],
            'description': event_config['description'],
            'duration': event_config['duration'],
            'color': event_config['color'],
        }
    
    def get_current_event_info(self) -> Optional[Dict[str, Any]]:
        if not self.current_event:
            return None
        
        event_config = EVENT_CONFIG['events'][self.current_event]
        return {
            'key': self.current_event,
            'name': event_config['name'],
            'description': event_config['description'],
            'remaining_time': self.event_remaining_time,
            'color': event_config['color'],
        }
    
    def get_event_multiplier(self, multiplier_type: str) -> float:
        if not self.current_event:
            return 1.0
        
        event_config = EVENT_CONFIG['events'][self.current_event]
        
        if multiplier_type == 'house_gold' and 'house_gold_multiplier' in event_config:
            return event_config['house_gold_multiplier']
        elif multiplier_type == 'park_effect' and 'park_effect_multiplier' in event_config:
            return event_config['park_effect_multiplier']
        
        return 1.0
    
    def get_event_environment_damage(self) -> int:
        if not self.current_event:
            return 0
        
        event_config = EVENT_CONFIG['events'][self.current_event]
        if 'environment_damage_per_second' in event_config:
            return event_config['environment_damage_per_second']
        
        return 0
    
    def has_active_event(self) -> bool:
        return self.current_event is not None
