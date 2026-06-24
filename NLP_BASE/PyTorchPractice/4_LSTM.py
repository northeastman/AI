# 测试：LSTM 层

# 0. LSTM 层的结构
batch_size = 1
num_embeddings = 4
embedding_dim = 3
hidden_size = 2 

# 1. pytorch 实现
import torch
import torch.nn as nn

lstm = nn.LSTM(input_size=embedding_dim, hidden_size=hidden_size, num_layers=1, bias=True, batch_first=True)
x = torch.randn(batch_size, num_embeddings, embedding_dim)
y = lstm(x)

print('参数：', lstm.state_dict()) # (W_ii|W_if|W_ig|W_io) 参数合并放到一个 tensor 中
print(lstm.state_dict().keys())
print("输入：", x, "形状：", x.shape)
print("输出：", y, "形状：", y[0].shape, y[1][0].shape, y[1][1].shape)

# 2. 手动实现
import numpy as np
def sigmoid(x):
    return 1 / (1 + np.exp(-x))

x = x.numpy()
weight_ih_l0 = lstm.state_dict()['weight_ih_l0'].numpy()
weight_hh_l0 = lstm.state_dict()['weight_hh_l0'].numpy()
bias_ih_l0 = lstm.state_dict()['bias_ih_l0'].numpy()
bias_hh_l0 = lstm.state_dict()['bias_hh_l0'].numpy()
c0 = np.zeros((1, hidden_size))
h0 = np.zeros((1, hidden_size))
h = []
for i in range(num_embeddings):
    xi = x[:, i, :]
    # 输入门
    l, r = 0, 1 * hidden_size
    i_t = sigmoid(xi @ weight_ih_l0[l:r, :].T + h0 @ weight_hh_l0[l:r, :].T + bias_ih_l0[l:r] + bias_hh_l0[l:r])
    # 遗忘门
    l, r = 1 * hidden_size, 2 * hidden_size
    f_t = sigmoid(xi @ weight_ih_l0[l:r, :].T + h0 @ weight_hh_l0[l:r, :].T + bias_ih_l0[l:r] + bias_hh_l0[l:r])
    # 细胞状态
    l, r = 2 * hidden_size, 3 * hidden_size
    g_t= np.tanh(xi @ weight_ih_l0[l:r, :].T + h0 @ weight_hh_l0[l:r, :].T + bias_ih_l0[l:r] + bias_hh_l0[l:r])
    # 输出门
    l, r = 3 * hidden_size, 4 * hidden_size
    o_t = sigmoid(xi @ weight_ih_l0[l:r, :].T + h0 @ weight_hh_l0[l:r, :].T + bias_ih_l0[l:r] + bias_hh_l0[l:r])
    # 更新细胞状态
    c_t = f_t * c0 + i_t * g_t
    # 隐藏状态
    h_t = o_t * np.tanh(c_t)
    h.append(h_t)
    c0, h0 = c_t, h_t

print("框架实现输出：", y)    
print("手动实现输出：", np.array(h), np.array(h0), np.array(c0))