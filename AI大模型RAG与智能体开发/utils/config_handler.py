'''
配置文件处理工具
支持 JSON / YAML / INI 格式的配置文件读取、写入和动态访问
'''
import os
import json


class ConfigHandler:
    '''配置文件处理器，支持 JSON / YAML / INI 格式'''

    def __init__(self, config_path: str):
        '''
        初始化配置处理器
        Args:
            config_path: 配置文件路径
        '''
        self.config_path = config_path
        self._config = {}
        self._load()

    # ==================== 公共方法 ====================

    def get(self, key: str, default=None):
        '''
        获取配置项，支持点号分隔的多级 key（如 "model.name"）
        Args:
            key: 配置键名，多级用 "." 分隔
            default: 键不存在时的默认值
        Returns:
            配置值，或 default
        '''
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value):
        '''
        设置配置项，支持点号分隔的多级 key
        Args:
            key: 配置键名
            value: 配置值
        '''
        keys = key.split('.')
        target = self._config
        for k in keys[:-1]:
            if k not in target or not isinstance(target[k], dict):
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value

    def to_dict(self) -> dict:
        '''返回配置的字典副本'''
        return dict(self._config)

    def save(self, path: str = None):
        '''
        将当前配置保存到文件
        Args:
            path: 保存路径，默认使用初始化时的路径
        '''
        save_path = path or self.config_path
        ext = os.path.splitext(save_path)[1].lower()

        os.makedirs(os.path.dirname(save_path) or '.', exist_ok=True)

        if ext in ('.yaml', '.yml'):
            self._save_yaml(save_path)
        elif ext == '.ini':
            self._save_ini(save_path)
        else:
            self._save_json(save_path)

    def reload(self):
        '''重新加载配置文件'''
        self._load()

    # ==================== 私有方法 ====================

    def _load(self):
        '''根据文件扩展名自动选择加载方式'''
        if not os.path.exists(self.config_path):
            self._config = {}
            return

        ext = os.path.splitext(self.config_path)[1].lower()

        if ext in ('.yaml', '.yml'):
            self._load_yaml()
        elif ext == '.ini':
            self._load_ini()
        else:
            self._load_json()

    def _load_json(self):
        '''加载 JSON 配置'''
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = json.load(f)

    def _save_json(self, path: str):
        '''保存为 JSON 格式'''
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)

    def _load_yaml(self):
        '''加载 YAML 配置'''
        import yaml
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f) or {}

    def _save_yaml(self, path: str):
        '''保存为 YAML 格式'''
        import yaml
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(self._config, f, allow_unicode=True, default_flow_style=False)

    def _load_ini(self):
        '''加载 INI 配置'''
        import configparser
        parser = configparser.ConfigParser()
        parser.read(self.config_path, encoding='utf-8')
        self._config = {section: dict(parser[section]) for section in parser.sections()}

    def _save_ini(self, path: str):
        '''保存为 INI 格式'''
        import configparser
        parser = configparser.ConfigParser()
        for section, values in self._config.items():
            if isinstance(values, dict):
                parser[section] = {k: str(v) for k, v in values.items()}
        with open(path, 'w', encoding='utf-8') as f:
            parser.write(f)

    def __repr__(self):
        return f"ConfigHandler(path='{self.config_path}', keys={list(self._config.keys())})"
