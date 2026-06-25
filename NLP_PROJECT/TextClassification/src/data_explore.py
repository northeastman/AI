# 切换到项目目录
import os, sys
from pathlib import Path
PROJECT_DIR = Path.cwd() / 'NLP_PROJECT'
os.chdir(PROJECT_DIR)
sys.path.append(str(PROJECT_DIR))


import matplotlib.pyplot as plt
from collections import Counter
from TextClassification.src.tools import *
from TextClassification.src.model_model import *

# 配置国内镜像
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
# 配置代理
set_proxy()


# ─────────────────────────────────────────────────────────────────────────────
# 1. 类别分布分析
# ─────────────────────────────────────────────────────────────────────────────
def analyze_label_distribution(data, id2name, split_name, output_dir: Path):
    labels = [item["label"] for item in data]
    counts = Counter(labels)
    sorted_items = sorted(counts.items(), key=lambda x: x[0])

    names = [id2name[lid] for lid, _ in sorted_items]
    cnts  = [cnt for _, cnt in sorted_items]

    print(f"\n{'='*50}")
    print(f"【{split_name}】类别分布（共 {len(data)} 条）")
    print(f"{'='*50}")
    max_cnt, min_cnt = max(cnts), min(cnts)
    for (lid, cnt), name in zip(sorted_items, names):
        bar = "█" * (cnt * 30 // max_cnt)
        print(f"  {lid:2d} {name:4s} | {bar:<30s} {cnt:6d} ({cnt/len(data)*100:.1f}%)")
    print(f"\n  最多类: {id2name[max(counts, key=counts.get)]} ({max_cnt} 条)")
    print(f"  最少类: {id2name[min(counts, key=counts.get)]} ({min_cnt} 条)")
    print(f"  不均衡比 (max/min): {max_cnt/min_cnt:.1f}x")

    fig, ax = plt.subplots(figsize=(12, 5))
    colors = sns.color_palette("husl", len(names))
    bars = ax.bar(names, cnts, color=colors, edgecolor="white", linewidth=0.5)
    for bar, cnt in zip(bars, cnts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                str(cnt), ha="center", va="bottom", fontsize=8)
    ax.set_title(f"TNEWS {split_name} — 类别分布", fontsize=13)
    ax.set_xlabel("类别")
    ax.set_ylabel("样本数")
    ax.tick_params(axis="x", rotation=30)
    plt.tight_layout()
    save_path = output_dir / f"label_dist_{split_name}.png"
    plt.savefig(save_path, dpi=150)
    plt.close()
    print(f"  图表已保存 → {save_path}")

    return counts

DATA_DIR = PROJECT_DIR / 'TextClassification/data'
data = load_jsonl(DATA_DIR / 'train.jsonl')
label_map = load_json(DATA_DIR / 'label_map.json')
id2name = label_map['id2name']


labels = [item["label"] for item in data]
counts = Counter(labels)
sorted_items = sorted(counts.items(), key=lambda x: x[0])


names = [id2name[lid] for lid, _ in sorted_items]
cnts  = [cnt for _, cnt in sorted_items]

{
        0: "100",
        1: "101"
    }

print(f"\n{'='*50}")
print(f"【{split_name}】类别分布（共 {len(data)} 条）")
print(f"{'='*50}")
max_cnt, min_cnt = max(cnts), min(cnts)
for (lid, cnt), name in zip(sorted_items, names):
    bar = "█" * (cnt * 30 // max_cnt)
    print(f"  {lid:2d} {name:4s} | {bar:<30s} {cnt:6d} ({cnt/len(data)*100:.1f}%)")
print(f"\n  最多类: {id2name[max(counts, key=counts.get)]} ({max_cnt} 条)")
print(f"  最少类: {id2name[min(counts, key=counts.get)]} ({min_cnt} 条)")
print(f"  不均衡比 (max/min): {max_cnt/min_cnt:.1f}x")

fig, ax = plt.subplots(figsize=(12, 5))
colors = sns.color_palette("husl", len(names))
bars = ax.bar(names, cnts, color=colors, edgecolor="white", linewidth=0.5)
for bar, cnt in zip(bars, cnts):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
            str(cnt), ha="center", va="bottom", fontsize=8)
ax.set_title(f"TNEWS {split_name} — 类别分布", fontsize=13)
ax.set_xlabel("类别")
ax.set_ylabel("样本数")
ax.tick_params(axis="x", rotation=30)
plt.tight_layout()
save_path = output_dir / f"label_dist_{split_name}.png"
plt.savefig(save_path, dpi=150)
plt.close()
print(f"  图表已保存 → {save_path}")

# ─────────────────────────────────────────────────────────────────────────────
# 2. 文本长度分析（字符级）
# ─────────────────────────────────────────────────────────────────────────────


# ─────────────────────────────────────────────────────────────────────────────
# 3. 文本长度分析（Token 级）
# ─────────────────────────────────────────────────────────────────────────────


# ─────────────────────────────────────────────────────────────────────────────
# 4. 各类别长度对比
# ─────────────────────────────────────────────────────────────────────────────



# ─────────────────────────────────────────────────────────────────────────────
# 5. 各类别样本展示
# ─────────────────────────────────────────────────────────────────────────────