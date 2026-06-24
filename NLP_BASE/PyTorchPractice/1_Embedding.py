# 测试：Embedding 层

# 0. Embedding 层的结构
num_embeddings = 10 # 词典大小
embedding_dim = 3 # embedding维度

# 1. pytorch实现
import torch
import torch.nn as nn

embedding = nn.Embedding(num_embeddings, embedding_dim)
x = torch.LongTensor([[1,2,4,5],[4,3,2,9]])
y = embedding(x)
print("权重：", embedding.weight, "形状：", embedding.weight.shape)
print("输入：", x, "形状：", x.shape)
print("输出：", y, "形状：", y.shape)
