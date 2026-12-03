'''
文件处理工具
提供文本/二进制文件的读写、复制、移动、删除及 MD5 计算等操作
'''
import os
import shutil
import hashlib


class FileHandler:
    '''文件处理工具类'''

    # ==================== 读取 ====================

    @staticmethod
    def read_text(file_path: str, encoding: str = 'utf-8') -> str:
        '''
        读取文本文件全部内容
        Args:
            file_path: 文件路径
            encoding: 编码格式
        Returns:
            文件内容字符串
        '''
        with open(file_path, 'r', encoding=encoding) as f:
            return f.read()

    @staticmethod
    def read_lines(file_path: str, encoding: str = 'utf-8') -> list:
        '''
        逐行读取文本文件
        Args:
            file_path: 文件路径
            encoding: 编码格式
        Returns:
            行列表（已去除末尾换行符）
        '''
        with open(file_path, 'r', encoding=encoding) as f:
            return [line.strip() for line in f.readlines()]

    @staticmethod
    def read_bytes(file_path: str) -> bytes:
        '''读取二进制文件'''
        with open(file_path, 'rb') as f:
            return f.read()

    # ==================== 写入 ====================

    @staticmethod
    def write_text(file_path: str, content: str, encoding: str = 'utf-8'):
        '''
        写入文本文件（覆盖）
        Args:
            file_path: 文件路径
            content: 写入内容
            encoding: 编码格式
        '''
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with open(file_path, 'w', encoding=encoding) as f:
            f.write(content)

    @staticmethod
    def append_text(file_path: str, content: str, encoding: str = 'utf-8'):
        '''
        追加写入文本文件
        Args:
            file_path: 文件路径
            content: 追加内容
            encoding: 编码格式
        '''
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with open(file_path, 'a', encoding=encoding) as f:
            f.write(content)

    @staticmethod
    def write_bytes(file_path: str, data: bytes):
        '''写入二进制文件'''
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with open(file_path, 'wb') as f:
            f.write(data)

    # ==================== 文件操作 ====================

    @staticmethod
    def copy(src: str, dst: str):
        '''
        复制文件
        Args:
            src: 源文件路径
            dst: 目标路径（文件或目录）
        '''
        os.makedirs(os.path.dirname(dst) or '.', exist_ok=True)
        shutil.copy2(src, dst)

    @staticmethod
    def move(src: str, dst: str):
        '''
        移动文件
        Args:
            src: 源文件路径
            dst: 目标路径
        '''
        os.makedirs(os.path.dirname(dst) or '.', exist_ok=True)
        shutil.move(src, dst)

    @staticmethod
    def delete(file_path: str) -> bool:
        '''
        删除文件
        Args:
            file_path: 文件路径
        Returns:
            True 表示删除成功，False 表示文件不存在
        '''
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

    @staticmethod
    def exists(file_path: str) -> bool:
        '''检查文件是否存在'''
        return os.path.exists(file_path)

    @staticmethod
    def get_size(file_path: str) -> int:
        '''获取文件大小（字节）'''
        return os.path.getsize(file_path)

    # ==================== MD5 ====================

    @staticmethod
    def md5_string(text: str, encoding: str = 'utf-8') -> str:
        '''
        计算字符串的 MD5 值
        Args:
            text: 输入字符串
            encoding: 编码格式
        Returns:
            MD5 十六进制字符串
        '''
        md5_obj = hashlib.md5()
        md5_obj.update(text.encode(encoding=encoding))
        return md5_obj.hexdigest()

    @staticmethod
    def md5_file(file_path: str, chunk_size: int = 8192) -> str:
        '''
        计算文件的 MD5 值
        Args:
            file_path: 文件路径
            chunk_size: 分块读取大小（字节）
        Returns:
            MD5 十六进制字符串
        '''
        md5_obj = hashlib.md5()
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                md5_obj.update(chunk)
        return md5_obj.hexdigest()
