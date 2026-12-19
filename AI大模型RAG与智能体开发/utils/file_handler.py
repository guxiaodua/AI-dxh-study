import os
import hashlib
from utils.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from utils.path_tool import get_abs_path

def get_file_md5_hex(filepath: str):  # 获取文件的md5的十六进制字符串
    if not os.path.exists(filepath):
        logger.error(f"[md5计算]文件{filepath}不存在")
        return

    if not os.path.isfile(filepath):
        logger.error(f"[md5计算]路径{filepath}不是文件")
        return

    md5_obj = hashlib.md5()
    chunk_size = 4096  # 4KB分片，避免文件过大爆内存
    try:
        with open(filepath, "rb") as f:  # 必须二进制读取
            while chunk := f.read(chunk_size):
                md5_obj.update(chunk)

            """
            chunk = f.read(chunk_size)
            while chunk:
                md5_obj.update(chunk)
                chunk = f.read(chunk_size)
            """
        md5_hex = md5_obj.hexdigest()
        return md5_hex
    except Exception as e:
        logger.error(f"计算文件{filepath}md5失败，{str(e)}")
        return None

def listdir_with_allowed_type(path: str, allowed_types: tuple[str]):
    files = []
    abs_path = get_abs_path(path)
    # print(f"【DEBUG】原始输入：{path}")
    # print(f"【DEBUG】转换后绝对路径：{abs_path}")
    # exist_flag = os.path.exists(abs_path)
    dir_flag = os.path.isdir(abs_path)
    # print(f"【DEBUG】是否存在：{exist_flag}")
    # print(f"【DEBUG】是否文件夹：{dir_flag}")

    if not dir_flag:
        logger.error(f"[listdir_with_allowed_type]{abs_path}不是文件夹")
        return []

    for f in os.listdir(abs_path):
        full_file = os.path.join(abs_path, f)
        if os.path.isfile(full_file) and f.endswith(allowed_types):
            files.append(full_file)
    # print(f"【DEBUG】收集到文件列表：{files}")
    return files


def pdf_loader(filepath: str, passwd=None) -> list[Document]:
    return PyPDFLoader(filepath, passwd).load()

# def txt_loader(filepath: str) -> list[Document]:
#     return TextLoader(filepath).load()

def txt_loader(filepath):
    try:
        return TextLoader(filepath, encoding="utf-8").load()
    except UnicodeDecodeError:
        return TextLoader(filepath, encoding="gbk").load()
