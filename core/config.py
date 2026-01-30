import json
import os
from typing import Dict, Any

class ConfigManager:
    """
    配置管理类 (单例模式)
    负责加载和保存应用的全局配置。
    """
    _instance = None
    _config_path = "config.json"
    
    # 默认配置
    _default_config = {
        "ssh_connections": {},  # SSH 连接列表
        "db_connections": {},   # 数据库连接列表
        "theme": "dark",        # 主题设置
        "window_size": [1200, 800] # 默认窗口大小
    }

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance.config = cls._instance._load_config()
        return cls._instance

    def _load_config(self) -> Dict[str, Any]:
        """从文件加载配置，如果不存在则使用默认值"""
        if not os.path.exists(self._config_path):
            return self._default_config.copy()
        
        try:
            with open(self._config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}, 使用默认配置")
            return self._default_config.copy()

    def save_config(self):
        """保存当前配置到文件"""
        try:
            with open(self._config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置文件失败: {e}")

    def get(self, key: str, default=None):
        """获取配置项"""
        return self.config.get(key, default)

    def set(self, key: str, value: Any):
        """设置配置项并保存"""
        self.config[key] = value
        self.save_config()

# 全局单例实例
config_manager = ConfigManager()
