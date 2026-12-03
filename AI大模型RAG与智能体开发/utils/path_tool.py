'''
路径工具
提供项目根目录定位和相对路径转绝对路径的功能
'''
import os


def get_project_root() -> str:
    '''
    获取工程所在的根目录
    以本文件（utils/path_tool.py）为基准，向上两级即为项目根目录
    Returns:
        项目根目录的绝对路径
    '''
    # 当前文件所在目录: utils/
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 向上一级即为项目根目录
    return os.path.dirname(current_dir)


def get_abs_path(relative_path: str) -> str:
    '''
    传递相对路径，得到基于项目根目录的绝对路径
    Args:
        relative_path: 相对于项目根目录的路径，如 "data/config.json"
    Returns:
        绝对路径字符串
    示例:
        get_abs_path("data/config.json")
        => "C:/项目根目录/data/config.json"
    '''
    root = get_project_root()
    return os.path.join(root, relative_path)


if __name__ == '__main__':
    print("项目根目录:", get_project_root())
    print("绝对路径示例:", get_abs_path("data/config.json"))
