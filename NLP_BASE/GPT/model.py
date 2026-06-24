from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F

class CausalSelfAttention(nn.Module):
    def __init__(self, config):
        super(CausalSelfAttention, self).__init__()
        self.config = config

class MLP(nn.Module):
    def __init__(self, config):
        super(MLP, self).__init__()
        self.config = config

class Block(nn.Module):

    def __init__(self, config):
        super(Block, self).__init__()
        self.config = config

@dataclass
class GPTConfig:
    block_size: int = 1024
    vocab_size: int = 50304 # GPT-2 vocab_size of 50257, padded up to nearest multiple of 64 for efficiency
    n_layer: int = 12
    n_head: int = 12
    n_embd: int = 768
    dropout: float = 0.0
    bias: bool = True # True: bias in Linears and LayerNorms, like GPT-2. False: a bit better and faster

class GPT(nn.Module):
    def __init__(self, config: GPTConfig):
        super(GPT, self).__init__()
        self.block_size = config.block_size
        self.vocab_size = config.vocab_size
        self.n_layer = config.n_layer
        self.n_head = config.n_head
        self.n_embd = config.n_embd
        self.dropout = config.dropout
        self.bias = config.bias

        self.token_embedding_table = nn.Embedding(config.vocab_size, config.n_embd)