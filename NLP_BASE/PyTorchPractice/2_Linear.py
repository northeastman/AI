# 测试：线性层/全链接层

# 0. Linear 层的结构
batch_size = 1
in_features = 10
out_features = 5

# 1. pytorch实现
import torch
import torch.nn as nn

linear = nn.Linear(in_features, out_features, bias=True)
x = torch.randn(batch_size, in_features)
y = linear(x)

print("权重：", linear.weight, "形状：", linear.weight.shape)
print("偏置：", linear.bias, "形状：", linear.bias.shape)
print("输入：", x, "形状：", x.shape)
print("输出：", y, "形状：", y.shape)


# 2. 手动实现
w, b = linear.state_dict()['weight'].numpy(), linear.state_dict()['bias'].numpy()
x = x.numpy()
y = x @ w.T + b

print("框架实现输出：", y, "形状：", y.shape)
print("手动实现输出：", y, "形状：", y.shape)