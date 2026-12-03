'''
提示词加载工具
支持从文件（.txt / .json / .yaml）加载提示词模板，支持变量替换
'''
import os
import json


class PromptLoader:
    '''提示词加载器'''

    def __init__(self, prompt_dir: str = None):
        '''
        初始化提示词加载器
        Args:
            prompt_dir: 提示词文件所在目录的绝对路径，默认为项目下的 prompts 目录
        '''
        if prompt_dir is None:
            from utils.path_tool import PathTool
            prompt_dir = PathTool.root('prompts')
        self.prompt_dir = prompt_dir

    # ==================== 公共方法 ====================

    def load(self, name: str, **kwargs) -> str:
        '''
        加载提示词模板并替换变量
        Args:
            name: 提示词文件名（如 "rag_system"、"agent.txt"）
            **kwargs: 模板变量，用 {key} 占位符替换
        Returns:
            替换变量后的提示词字符串
        '''
        file_path = self._resolve_path(name)
        content = self._read_file(file_path)
        if kwargs:
            content = self._format(content, **kwargs)
        return content

    def load_template(self, name: str) -> str:
        '''
        加载提示词原始模板（不做变量替换）
        Args:
            name: 提示词文件名
        Returns:
            原始模板字符串
        '''
        file_path = self._resolve_path(name)
        return self._read_file(file_path)

    def load_json_prompts(self, name: str) -> dict:
        '''
        从 JSON 文件加载多个提示词（按 key 组织）
        Args:
            name: JSON 文件名
        Returns:
            包含多个提示词的字典
        '''
        file_path = self._resolve_path(name)
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def list_prompts(self) -> list:
        '''
        列出提示词目录下所有可用文件
        Returns:
            文件名列表
        '''
        if not os.path.isdir(self.prompt_dir):
            return []
        return sorted(os.listdir(self.prompt_dir))

    # ==================== 私有方法 ====================

    def _resolve_path(self, name: str) -> str:
        '''解析文件名到完整路径，自动尝试常见扩展名'''
        # 如果已经是完整路径且存在，直接返回
        if os.path.isfile(name):
            return name

        # 在 prompt_dir 下查找
        candidates = [
            os.path.join(self.prompt_dir, name),
            os.path.join(self.prompt_dir, name + '.txt'),
            os.path.join(self.prompt_dir, name + '.json'),
            os.path.join(self.prompt_dir, name + '.yaml'),
            os.path.join(self.prompt_dir, name + '.yml'),
        ]

        for path in candidates:
            if os.path.isfile(path):
                return path

        raise FileNotFoundError(f"提示词文件未找到: {name}，已搜索目录: {self.prompt_dir}")

    @staticmethod
    def _read_file(file_path: str) -> str:
        '''读取文本文件内容'''
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()

    @staticmethod
    def _format(template: str, **kwargs) -> str:
        '''
        安全地替换模板变量
        使用 str.format_map + defaultdict，未匹配的变量保留原始占位符
        '''
        from collections import defaultdict

        class SafeDict(defaultdict):
            def __missing__(self, key):
                return '{' + key + '}'

        return template.format_map(SafeDict(kwargs))
