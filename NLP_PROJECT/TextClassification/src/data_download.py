# 切换到项目目录
import os, sys
from pathlib import Path
PROJECT_DIR = Path('F:/workspace/python/NLP_PROJECT')
PROJECT_DIR = Path.cwd() / 'NLP_PROJECT'
os.chdir(PROJECT_DIR)
sys.path.append(str(PROJECT_DIR))


from collections import Counter
from datasets import load_dataset
from TextClassification.src.tools import *


# 配置国内镜像
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
# 配置代理
set_proxy()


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

def build_label_map():
    labels = list(LABEL_CODE_TO_NAME.keys())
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

LABEL_MAP = build_label_map()

def print_stats(dataset):
    # 统计每个数据集的标签分布
    for name, ds in dataset.items():
        print(f"\n  [数据集: {name}]")
        print(f"    样本数: {len(ds)}")
        label_counts = Counter(ds['label'])
        label_counts = {LABEL_MAP['id2name'].get(k, '未知'): v for k, v in label_counts.items()}
        print(f"    标签分布: {label_counts}")


def preview(path, n=3):
    print(f"\n   [预览 前 {n} 条]")
    for i, row in enumerate(load_jsonl(path)):
        if i >= n:
            break
        print(f"[{row['idx']}] {row['sentence']!r} -> {LABEL_MAP['id2name'][row['label']]!r}")
            

def download_clue_tnews():
    # 创建缓存目录    
    print(f"\n  [创建缓存目录]")
    CACHE_DIR = mkdir_in_project('cache')
    DATA_DIR = mkdir_in_project('TextClassification/data')
    
    # 加载数据集
    print(f"\n  [下载数据集: tnews]")
    dataset = load_dataset(path='clue/clue', name='tnews', cache_dir=CACHE_DIR)

    # 保存数据集
    print(f"\n  [保存数据集]")
    save_jsonl(dataset['train'], DATA_DIR / 'train.jsonl')
    save_jsonl(dataset['test'], DATA_DIR / 'test.jsonl')
    save_jsonl(dataset['validation'], DATA_DIR / 'validation.jsonl')

    # 保存标签映射
    print(f"\n  [保存标签映射]")
    save_json(LABEL_MAP, DATA_DIR / 'label_map.json')

    # 打印统计信息
    print(f"\n  [打印统计信息]")
    print_stats(dataset)

    # 预览数据
    print(f"\n  [预览数据]")
    preview(DATA_DIR / 'train.jsonl')


if __name__ == '__main__':
    download_clue_tnews()

