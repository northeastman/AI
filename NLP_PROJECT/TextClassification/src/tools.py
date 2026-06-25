import os
import json
from pathlib import Path

def set_proxy(ip: str="127.0.0.1", port: int=63315):
    # 配置代理
    os.environ["http_proxy"] = f"http://{ip}:{port}"
    os.environ["https_proxy"] = f"http://{ip}:{port}"
    return None


def mkdir_in_project(dir: str):
    '''
    获取缓存目录
    '''
    try:
        # 如果是脚本运行，__file__ 存在
        dir = Path(__file__).parent.parent.parent / dir
    except NameError:
        # 交互式环境，返回当前工作目录或用户指定的路径
        dir = Path.cwd() / dir  # 或者返回一个默认路径
    dir.mkdir(parents=True, exist_ok=True)
    return dir
    

def save_jsonl(rows, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')


def load_jsonl(path: str):
    with open(path, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f]
    

def save_json(data, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def load_json(path: str):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)