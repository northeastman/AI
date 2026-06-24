# 测试：RNN层

# 0. RNN层的结构
batch_size = 1
num_embeddings = 4
embedding_dim = 3
hidden_size = 2

# 1. pytorch实现
import torch
import torch.nn as nn

rnn = nn.RNN(input_size=embedding_dim, hidden_size=hidden_size, num_layers=1, bias=True, batch_first=True)
x = torch.randn(batch_size, num_embeddings, embedding_dim)
y = rnn(x)

print('词向量权重：', rnn.weight_ih_l0, "形状：", rnn.weight_ih_l0.shape)
print('词向量偏置：', rnn.bias_ih_l0, "形状：", rnn.bias_ih_l0.shape)
print('隐状态权重：', rnn.weight_hh_l0, "形状：", rnn.weight_hh_l0.shape)
print('隐状态偏置：', rnn.bias_hh_l0, "形状：", rnn.bias_hh_l0.shape)
print("输入：", x, "形状：", x.shape)
print("输出：", y, "形状：", y[0].shape, y[1].shape)

# 2. 手动实现
import numpy as np

weight_ih_l0 = rnn.state_dict()['weight_ih_l0'].numpy()
weight_hh_l0 = rnn.state_dict()['weight_hh_l0'].numpy()
bias_ih_l0 = rnn.state_dict()['bias_ih_l0'].numpy()
bias_hh_l0 = rnn.state_dict()['bias_hh_l0'].numpy()

x = x.numpy()
h0 = np.zeros((1, hidden_size))
h = []
for i in range(num_embeddings):
    xi = x[:, i, :]
    hi = np.tanh(xi @ weight_ih_l0.T + h0 @ weight_hh_l0.T + bias_ih_l0 + bias_hh_l0)
    h.append(hi)
    h0 = hi

print("框架实现输出：", y)
print("手动实现输出：", np.array(h), np.array(h0))


