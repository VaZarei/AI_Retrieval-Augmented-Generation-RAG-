import json
from typing import List, Dict, Any

class ConfigRepository:
    def __init__(self, json_path: str):
        self.json_path = json_path

    def get_departments_config(self) -> List[Dict[str, Any]]:
        """خواندنی داده‌ها از جی‌سون - آماده برای جایگزینی با Postgres"""
        try:
            with open(self.json_path, 'r') as f:
                data = json.load(f)
                return data.get("departments", [])
        except FileNotFoundError:
            return []