import json
import os
import re
from datetime import datetime

class StorageManager:
    """
    QuantumLink 本地数据存储管理
    """
    def __init__(self):
        self.base_dir = os.path.join(os.path.expanduser("~"), ".omnidevtool", "api")
        self._ensure_dir()
        
        self.env_file = os.path.join(self.base_dir, "environments.json")
        self.history_file = os.path.join(self.base_dir, "history.json")
        
        self.environments = self._load_json(self.env_file, default={
            "dev": {"host": "localhost:8080", "token": ""},
            "prod": {"host": "api.example.com", "token": ""}
        })
        self.history = self._load_json(self.history_file, default=[])

    def _ensure_dir(self):
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir)

    def _load_json(self, path, default=None):
        if not os.path.exists(path):
            return default
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return default

    def _save_json(self, path, data):
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving {path}: {e}")

    # --- Environment ---
    def get_environments(self):
        return self.environments

    def save_environment(self, name, data):
        self.environments[name] = data
        self._save_json(self.env_file, self.environments)

    def delete_environment(self, name):
        if name in self.environments:
            del self.environments[name]
            self._save_json(self.env_file, self.environments)

    # --- History ---
    def add_history(self, request_data, response_summary):
        """
        添加历史记录
        request_data: {method, url, headers, body, params}
        response_summary: {status, time_ms, size_kb}
        """
        entry = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "request": request_data,
            "response": response_summary
        }
        # Insert at beginning
        self.history.insert(0, entry)
        # Keep max 100
        if len(self.history) > 100:
            self.history = self.history[:100]
        self._save_json(self.history_file, self.history)
        return entry

    def get_history(self):
        return self.history

    def clear_history(self):
        self.history = []
        self._save_json(self.history_file, self.history)


class VariableEngine:
    """
    变量替换引擎
    """
    def __init__(self, env_data):
        self.env_data = env_data # dict of current environment variables

    def replace(self, text):
        """
        替换文本中的 {{key}} 变量
        """
        if not text or not isinstance(text, str):
            return text
            
        # Find all {{key}} patterns
        pattern = re.compile(r"\{\{(.+?)\}\}")
        
        def replace_match(match):
            key = match.group(1).strip()
            return str(self.env_data.get(key, match.group(0))) # Return original if not found
            
        return pattern.sub(replace_match, text)

    def replace_dict(self, data):
        """
        递归替换字典中的变量
        """
        if isinstance(data, dict):
            return {k: self.replace_dict(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self.replace_dict(item) for item in data]
        elif isinstance(data, str):
            return self.replace(data)
        else:
            return data
