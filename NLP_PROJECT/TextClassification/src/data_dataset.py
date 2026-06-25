# 切换到项目目录
import os, sys
from pathlib import Path
PROJECT_DIR = Path('F:/workspace/python/NLP_PROJECT')
PROJECT_DIR = Path.cwd() / 'NLP_PROJECT'
os.chdir(PROJECT_DIR)
sys.path.append(str(PROJECT_DIR))

from pathlib import Path
from torch.utils.data import Dataset, DataLoader
from transformers import BertTokenizer
import torch
from TextClassification.src.tools import *
from TextClassification.src.model_model import *

# 配置国内镜像
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
# 配置代理
set_proxy()


class TnewsDataset(Dataset):
    def __init__(self, data, tokenizer, max_length):
        self.data = data
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data[idx]
        encoding = self.tokenizer(
            item['sentence'],
            max_length=self.max_length,
            padding='max_length',
            truncation=True, 
            return_tensors='pt'
        )
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'token_type_ids': encoding['token_type_ids'].flatten(),
            'label': torch.tensor(item['label'], dtype=torch.long)
        }
    

def bulid_dataloader(
        data_dir: Path,   # 数据目录路径
        tokenizer: BertTokenizer,   # BERT分词器，用于文本处理
        max_length,   # 文本最大长度，超过将被截断
        batch_size,  # 每个batch的大小
        num_workers=0
):
    train_ds = load_jsonl(data_dir / 'train.jsonl')
    val_ds = load_jsonl(data_dir / 'validation.jsonl')
    test_ds = load_jsonl(data_dir / 'test.jsonl')
    
    train_ds = TnewsDataset(train_ds, tokenizer, max_length)
    val_ds = TnewsDataset(val_ds, tokenizer, max_length)
    test_ds = TnewsDataset(test_ds, tokenizer, max_length)

    train_dataloader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=num_workers)
    val_dataloader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers)
    test_dataloader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers)

    print(f"DataLoader 构建完成")
    print(f"  train: {len(train_ds)} 条, {len(train_dataloader)} batch")
    print(f"  val  : {len(val_ds)} 条, {len(val_dataloader)} batch")
    print(f"  test : {len(test_ds)} 条, {len(test_dataloader)} batch")

    return train_dataloader, val_dataloader, test_dataloader



if __name__ == '__main__':
    DATA_DIR = PROJECT_DIR / 'TextClassification/data'
    tokenizer = load_tokenizer('bert-base-chinese')
    train_loader, val_loader, _ = bulid_dataloader(DATA_DIR, tokenizer, 512, 32)

    # # 语法测试
    # DATA_DIR = Path(PROJECT_DIR) / 'TextClassification/data'
    # tokenizer = load_tokenizer('bert-base-chinese')
    # item = load_jsonl(DATA_DIR / 'train.jsonl')[0]
    # encoding = tokenizer(
    #     item['sentence'],
    #     max_length=512,
    #     padding='max_length',
    #     truncation=True, 
    #     return_tensors='pt'
    # )
    # encoding['input_ids'].shape
    # encoding['input_ids'].flatten().shape
    # encoding['input_ids'].squeeze().shape