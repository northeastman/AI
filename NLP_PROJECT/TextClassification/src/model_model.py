# 切换到项目目录
import os, sys
from pathlib import Path
PROJECT_DIR = Path('F:/workspace/python/NLP_PROJECT')
PROJECT_DIR = Path.cwd() / 'NLP_PROJECT'
os.chdir(PROJECT_DIR)
sys.path.append(str(PROJECT_DIR))


from transformers import AutoModel, AutoTokenizer, AutoConfig
from transformers import logging
import torch.nn as nn
from TextClassification.src.tools import *

# 配置国内镜像
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
# 配置代理
set_proxy(port=7890)


def load_model(pretrained_model_name_or_path, config=None):
    MODEL_DIR = mkdir_in_project("pretrain_models")
    prev_verbosity = logging.get_verbosity() # 保存之前的日志级别
    logging.set_verbosity_error() # 设置为只显示错误信息
    model = AutoModel.from_pretrained(pretrained_model_name_or_path, cache_dir=MODEL_DIR, config=config)
    logging.set_verbosity(prev_verbosity) # 恢复之前的日志级别
    return model

def load_tokenizer(pretrained_model_name_or_path):
    MODEL_DIR = mkdir_in_project("pretrain_models")
    prev_verbosity = logging.get_verbosity() # 保存之前的日志级别
    logging.set_verbosity_error() # 设置为只显示错误信息
    tokenizer = AutoTokenizer.from_pretrained(pretrained_model_name_or_path, cache_dir=MODEL_DIR)
    logging.set_verbosity(prev_verbosity) # 恢复之前的日志级别
    return tokenizer

def load_config(pretrained_model_name_or_path):
    MODEL_DIR = mkdir_in_project("pretrain_models")
    prev_verbosity = logging.get_verbosity() # 保存之前的日志级别
    logging.set_verbosity_error() # 设置为只显示错误信息
    config = AutoConfig.from_pretrained(pretrained_model_name_or_path, cache_dir=MODEL_DIR)
    logging.set_verbosity(prev_verbosity) # 恢复之前的日志级别
    return config

def print_model_parameters(model):
    # 打印模型参数信息
    print(model.state_dict().keys())
    # 打印参数名称和形状
    print('[参数详细信息]')
    for name, param in model.named_parameters():
        print(f"名称: {name:>50} | 形状: {str(list(param.shape)):>10} | 是否可训练: {param.requires_grad}")
    # 打印总参数量和可训练参数量
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print('[参数量]')
    print(f"总参数量: {total_params:>10} | 可训练参数量: {trainable_params:>10} | 不可训练参数量: {total_params - trainable_params}")
    return None

def bulid_BertTextClassifier(bert_path, num_labels, pool, dropout, num_hidden_layers=None):
    model = BertTextClassifier(bert_path, num_labels, pool, dropout, num_hidden_layers)
    print_model_parameters(model)
    return model
    
class BertTextClassifier(nn.Module):
    POOL_OPTIONS = ("cls", "mean", "max")

    def __init__(self, pretrained_model_name_or_path, num_labels, pool, dropout: float = 0.1, num_hidden_layers=None):
        super().__init__()

        assert pool in self.POOL_OPTIONS, f"pool 必须是 {self.POOL_OPTIONS} 之一，收到: {pool}"
        self.pool = pool

        config = load_config(pretrained_model_name_or_path)
        config.num_hidden_layers = num_hidden_layers or config.num_hidden_layers
        self.bert = load_model(pretrained_model_name_or_path, config=config)

        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(config.hidden_size, num_labels)

    def forward(self, input_ids, attention_mask, token_type_ids):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask, token_type_ids=token_type_ids)
        pooled_output = self._pool(outputs.last_hidden_state, outputs.attention_mask)
        pooled_output = self.dropout(pooled_output)
        logits = self.classifier(pooled_output)
        return logits

    def _pool(self, last_hidden_state, attention_mask):
        mask = attention_mask.unsqueeze(-1).float()
        if self.pool == "cls":
            return last_hidden_state[:, 0, :]
        elif self.pool == "mean":
            sum_last_hidden_state = (last_hidden_state * mask).sum(dim=1)
            count = mask.sum(dim=1).clamp(min=1e-9)
            return sum_last_hidden_state / count
        elif self.pool == "max":
            masked_last_hidden_state = last_hidden_state + (1 - mask) * -1e9
            return masked_last_hidden_state.max(dim=1).values
        raise ValueError(f"pool 必须是 {self.POOL_OPTIONS} 之一，收到: {self.pool}")


if __name__ == '__main__':
    # print('=====================[下载 bert-base-chinese]=========================')
    # model = load_model('bert-base-chinese')
    # okenizer = load_tokenizer('bert-base-chinese')

    # 加载模型配置、模型、分词器
    config = load_config('bert-base-chinese')
    config.num_hidden_layers = 1
    model = load_model('bert-base-chinese', config=config)
    # model = load_model('bert-base-chinese')
    tokenizer = load_tokenizer('bert-base-chinese')

    # 打印模型参数信息
    print_model_parameters(model)

    # 向量化一句话
    encoding = tokenizer(
            '2018年去俄罗斯看世界杯得花多少钱？',
            max_length=20,
            truncation=True,       # 超出 max_length 时截断
            padding="max_length",  # 不足 max_length 时用 [PAD] 填充
            return_tensors="pt",   # 直接返回 PyTorch tensor
        )
    logits = model(encoding["input_ids"], encoding["attention_mask"], encoding["token_type_ids"])
    print(logits.last_hidden_state.shape, logits.pooler_output.shape)
    
    # 向量化两句话
    encoding = tokenizer(
            '2018年去俄罗斯','看世界杯得花多少钱？',
            max_length=20,
            truncation=True,       # 超出 max_length 时截断
            padding="max_length",  # 不足 max_length 时用 [PAD] 填充
            return_tensors="pt",   # 直接返回 PyTorch tensor
        )
    
    print('=====================[测试 bulid_BertTextClassifier]=========================')
    model = bulid_BertTextClassifier('bert-base-chinese', num_labels=2, pool='cls', dropout=0.1, num_hidden_layers=1)

