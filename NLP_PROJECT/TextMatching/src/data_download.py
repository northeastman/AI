from datasets import load_dataset


# ── 工具函数 ──────────────────────────────────────────────────────────────
from pathlib import Path
import os
import json

def mkdir(dir: str):
    '''
    获取缓存目录
    '''
    try:
        # 如果是脚本运行，__file__ 存在
        dir = Path(__file__).parent.parent.parent / dir
    except NameError:
        # 交互式环境，返回当前工作目录或用户指定的路径
        dir = Path.cwd() / 'NLP_PROJECT' / dir  # 或者返回一个默认路径
    dir.mkdir(parents=True, exist_ok=True)
    return dir
    

def set_proxy(ip: str="127.0.0.1",port: int='63315'):
    # 配置代理
    os.environ["http_proxy"] = f"http://{ip}:{port}"
    os.environ["https_proxy"] = f"http://{ip}:{port}"
    return None

def save_jsonl(rows, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')

def save_json(data, path: str):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def build_label_map(labels):
    # TNEWS 原始类别码 → 中文类别名
    LABEL_CODE_TO_NAME = {
        "100": "故事",
        "101": "文化",
        "102": "娱乐",
        "103": "体育",
        "104": "财经",
        "106": "房产",
        "107": "汽车",
        "108": "教育",
        "109": "科技",
        "110": "军事",
        "112": "旅游",
        "113": "国际",
        "114": "证券",
        "115": "农业",
        "116": "电竞",
    }
    id2code = {i: code for i, code in enumerate(labels)}
    id2name = {i: LABEL_CODE_TO_NAME[code] for i, code in id2code.items()}
    code2id = {code: i for i, code in enumerate(labels)}
    name2id = {LABEL_CODE_TO_NAME[code]: i for i, code in id2code.items()}
    return {
        'id2code': id2code,
        'id2name': id2name,
        'name2id': name2id,
        'code2id': code2id,
        'num_labels': len(labels)
    }

def download_clue_tnews():
    # 配置国内镜像
    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    # # 配置代理
    # set_proxy()

    # 创建缓存目录    
    CACHE_DIR = mkdir('cache')
    DATA_DIR = mkdir('TextMatching/data')
    
    # 加载数据集
    dataset = load_dataset(path='clue/clue', name='afqmc', cache_dir=CACHE_DIR)

    # 保存数据集
    save_jsonl(dataset['train'], DATA_DIR / 'train.jsonl')
    save_jsonl(dataset['test'], DATA_DIR / 'test.jsonl')
    save_jsonl(dataset['validation'], DATA_DIR / 'validation.jsonl')

    # 保存标签映射
    label_map = build_label_map(dataset['train'].features['label'].names)
    save_json(label_map, DATA_DIR / 'label_map.json')




def main():
    dataset.save_to_disk(DATA_DIR)

if __name__ == '__main__':
    main()



[row for row in dataset['train'][0:10]]
[row for row in dataset['train']][0:10]

def normalize_row(row):
    """统一字段名：sentence1 / sentence2 / label（0/1 整数）"""
    s1 = (row.get("sentence1") or row.get("text1") or row.get("query") or "")
    s2 = (row.get("sentence2") or row.get("text2") or row.get("candidate") or "")
    # score 字段在 C-MTEB / FinanceMTEB 中就是 0/1
    label = int(row.get("label", row.get("score", 0)))
    return {"sentence1": str(s1), "sentence2": str(s2), "label": label}
rows = [normalize_row(r) for r in dataset['train']]

[normalize_row(r) for r in dataset['train']][0:10]