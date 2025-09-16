from langchain.tools import tool
import os

MEMORY_FILE_PATH = "memory.txt"

@tool
def read_memory():
    """
    读取用户的游戏记忆。
    返回存储在本地 memory.txt 中的内容。
    """
    if not os.path.exists(MEMORY_FILE_PATH):
        return "暂无记忆记录。"
    with open(MEMORY_FILE_PATH, "r", encoding="utf-8") as f:
        return f.read()

@tool
def write_memory(new_info: str):
    """
    更新或添加用户的游戏记忆。
    
    参数:
        new_info (str): 用户提供的新信息，例如角色门派、重大选择等。
    """
    current_memory = ""
    if os.path.exists(MEMORY_FILE_PATH):
        with open(MEMORY_FILE_PATH, "r", encoding="utf-8") as f:
            current_memory = f.read()
    
    updated_memory = current_memory + "\n" + new_info if current_memory else new_info

    with open(MEMORY_FILE_PATH, "w", encoding="utf-8") as f:
        f.write(updated_memory)
    
    return "记忆已更新。"
