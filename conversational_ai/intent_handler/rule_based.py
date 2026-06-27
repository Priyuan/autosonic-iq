"""
Rule-based intent handler for automotive commands
Reference: Pattern matching for automotive intents
"""

import re
import yaml
from pathlib import Path

class RuleBasedIntentHandler:
    def __init__(self, config_path: str = None):
        """
        Initialize with intent configuration
        """
        if config_path:
            with open(config_path, 'r') as f:
                self.intents = yaml.safe_load(f)
        else:
            self.intents = self._load_default_intents()
        
        self.vehicle_state = {
            'temperature': 72,
            'volume': 50,
            'destination': None,
            'is_navigating': False
        }
    
    def _load_default_intents(self):
        """Load default intent patterns"""
        return {
            'navigation': {
                'patterns': [
                    r'navigate to (.+)',
                    r'directions to (.+)',
                    r'go to (.+)',
                    r'route to (.+)'
                ],
                'action': 'navigate'
            },
            'climate': {
                'patterns': [
                    r'set temperature to (\d+)',
                    r'turn on ac',
                    r'turn on heater',
                    r'climate control',
                    r'temperature'
                ],
                'action': 'climate'
            },
            'music': {
                'patterns': [
                    r'play (.+)',
                    r'play song (.+)',
                    r'next song',
                    r'previous song',
                    r'increase volume',
                    r'decrease volume'
                ],
                'action': 'music'
            },
            'diagnostic': {
                'patterns': [
                    r'check engine',
                    r'vehicle status',
                    r'diagnostics',
                    r'fuel level',
                    r'tire pressure'
                ],
                'action': 'diagnostic'
            },
            'information': {
                'patterns': [
                    r'what is (.+)',
                    r'how to (.+)',
                    r'tell me about (.+)'
                ],
                'action': 'information'
            }
        }
    
    def process_command(self, text: str):
        """
        Process text and extract intent
        Reference: Regex-based intent extraction
        """
        text_lower = text.lower()
        
        for intent_name, intent_data in self.intents.items():
            for pattern in intent_data['patterns']:
                match = re.search(pattern, text_lower, re.IGNORECASE)
                if match:
                    # Extract entities from matches
                    entities = self._extract_entities(match, intent_name)
                    return {
                        'intent': intent_name,
                        'action': intent_data['action'],
                        'entities': entities,
                        'confidence': 1.0,
                        'text': text
                    }
        
        # Handle unknown command
        return {
            'intent': 'unknown',
            'action': 'unknown',
            'entities': {},
            'confidence': 0.0,
            'text': text
        }
    
    def _extract_entities(self, match, intent_name):
        """Extract entities from regex match"""
        entities = {}
        
        if intent_name == 'navigation' and match.groups():
            entities['destination'] = match.group(1)
        
        elif intent_name == 'climate' and match.groups():
            try:
                entities['temperature'] = int(match.group(1))
            except ValueError:
                entities['temperature'] = 72
        
        elif intent_name == 'music':
            if match.groups():
                entities['song'] = match.group(1)
        
        return entities
    
    def execute_action(self, action: str, entities: dict):
        """
        Execute the command action
        Reference: Action execution with vehicle state
        """
        responses = {
            'navigation': self._handle_navigation,
            'climate': self._handle_climate,
            'music': self._handle_music,
            'diagnostic': self._handle_diagnostic,
            'information': self._handle_information,
            'unknown': self._handle_unknown
        }
        
        handler = responses.get(action, self._handle_unknown)
        return handler(entities)
    
    def _handle_navigation(self, entities):
        destination = entities.get('destination', 'unknown location')
        self.vehicle_state['destination'] = destination
        self.vehicle_state['is_navigating'] = True
        return f"📍 Navigating to {destination}. Estimated arrival in 15 minutes."
    
    def _handle_climate(self, entities):
        if 'temperature' in entities:
            temp = entities['temperature']
            self.vehicle_state['temperature'] = temp
            return f"🌡️ Setting temperature to {temp}°F."
        else:
            current = self.vehicle_state['temperature']
            return f"🌡️ Climate control is currently at {current}°F."
    
    def _handle_music(self, entities):
        if 'song' in entities:
            return f"🎵 Playing '{entities['song']}'."
        elif 'increase volume' in entities.get('command', ''):
            self.vehicle_state['volume'] = min(100, self.vehicle_state['volume'] + 10)
            return f"🔊 Volume increased to {self.vehicle_state['volume']}%."
        else:
            return "🎵 Music playing. What would you like to hear?"
    
    def _handle_diagnostic(self, entities):
        return """🔧 Vehicle Diagnostics:
        • Engine: Normal
        • Battery: 85%
        • Fuel Level: 45%
        • Tire Pressure: 32 PSI
        • Oil Life: 65%"""
    
    def _handle_information(self, entities):
        return "I'll help you with that information. What specific details do you need?"
    
    def _handle_unknown(self, entities):
        return "I didn't understand that command. I can help with navigation, climate, music, diagnostics, or general information."