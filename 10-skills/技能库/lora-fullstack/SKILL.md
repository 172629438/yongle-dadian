---
name: lora-fullstack
description: "LoRA 全栈：大模型微调+SD LoRA 训练。触发：LoRA/微调/fine-tuning/PEFT/QLoRA/SD LoRA/Kohya/AI绘图模型训练。"
license: MIT
metadata:
  author: Hanako (融合自 openclaw/peft-fine-tuning + Jeffallan/fine-tuning-expert + qodex-ai/llm-fine-tuning-guide + 原创SD LoRA部分)
  version: "1.0.0"
  domain: [data-ml, image-gen]
  triggers:
    - LoRA
    - QLoRA
    - PEFT
    - fine-tuning
    - finetuning
    - 微调
    - 大模型训练
    - adapter
    - DoRA
    - AdaLoRA
    - SD LoRA
    - Kohya
    - LLaMA-Factory
    - 模型适配
    - 指令微调
    - RLHF
    - DPO
    - Civitai
    - AI绘图模型
  role: expert
  scope: both
  output-format: [code, analysis, tutorial]
  related-skills: [python-dev, ds-vision, seedance]
default-enabled: false
---

# LoRA 全栈技能 v1.0

覆盖两个完整方向：
- **Part A** — 大语言模型 LoRA/QLoRA/PEFT 微调（从数据集到部署的全流程）
- **Part B** — Stable Diffusion LoRA 模型训练与使用（Kohya SS + WebUI/ComfyUI + Civitai）

---

# Part A：大模型 LoRA/PEFT 微调

## A.1 LoRA 核心原理

**Low-Rank Adaptation** (Hu et al., 2021, Microsoft)：冻住预训练权重 W，旁路插入低秩分解矩阵 A·B（r ≪ d），只训练 A 和 B。

- 原始前向：`h = W·x`
- LoRA 前向：`h = W·x + (α/r)·A·B·x`
- 参数量：全量微调 → 100% | LoRA → 0.1%~1%
- 推理时 merge 进 W，零额外延迟

## A.2 方法选择速查

| 方法 | 训练参数占比 | 显存 | 速度 | 质量 | 适用场景 |
|------|------------|------|------|------|---------|
| **LoRA** | 0.1-1% | 低 | 快 | 好 | 通用微调首选 |
| **QLoRA** | 0.1-1% | 极低 | 中 | 好 | 消费级GPU（24GB以下） |
| **DoRA** | ~1%+10% | 略高 | 中 | 更好 | 质量优先任务 |
| **AdaLoRA** | 自适应 | 低 | 中 | 好 | 不想手动调rank |
| **rsLoRA** | 0.1-1% | 低 | 快 | 好 | 高rank实验（r≥64） |
| **Full FT** | 100% | 极高 | 慢 | 最高 | 小模型(<3B)或充足算力 |
| Prefix Tuning | ~0.1% | 低 | 中 | 一般 | 生成控制 |
| Prompt Tuning | ~0.001% | 极低 | 快 | 一般 | 简单任务适配 |

## A.3 Rank 选择指南

| Rank (r) | 可训练参数 | 显存 | 质量 | 使用场景 |
|----------|-----------|------|------|---------|
| 4 | ~3M | 极低 | 较低 | 简单任务、快速原型 |
| **8** | ~7M | 低 | 好 | **推荐起始点** |
| **16** | ~14M | 中 | 更好 | **通用微调主力** |
| 32 | ~27M | 较高 | 高 | 复杂任务 |
| 64 | ~54M | 高 | 最高 | 领域适配、70B模型 |

**经验法则：** `lora_alpha = 2 × r`（标准）、`lora_alpha = r`（保守，学习率效果弱）、`lora_alpha = 4 × r`（激进，学习率效果强）

**target_modules 选择：**
- LLaMA/Qwen/Mistral 系列：`["q_proj", "v_proj"]` 即可入门；追加 `["k_proj", "o_proj"]` 提升质量
- 全线性层方案：`"all-linear"`（最全面但稍慢）
- 注意力层 + FFN：`["q_proj", "v_proj", "k_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`

## A.4 完整代码 — LoRA 微调（HuggingFace PEFT + TRL）

```python
from datasets import load_dataset
from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments
from peft import LoraConfig, get_peft_model, TaskType
from trl import SFTTrainer
import torch

# 1. 加载模型
model_id = "meta-llama/Llama-3.1-8B"
tokenizer = AutoTokenizer.from_pretrained(model_id)
tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.bfloat16,
    device_map="auto",
)

# 2. LoRA 配置
lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=16,                          # rank
    lora_alpha=32,                  # 通常 2×r
    target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
)
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# 3. 数据集（Alpaca 格式）
dataset = load_dataset("json", data_files={"train": "train.jsonl", "test": "test.jsonl"})

def format_prompt(example):
    return {"text": f"### Instruction:\n{example['instruction']}\n\n### Response:\n{example['output']}"}

dataset = dataset.map(format_prompt)

# 4. 训练参数
training_args = TrainingArguments(
    output_dir="./checkpoints",
    num_train_epochs=3,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    learning_rate=2e-4,
    lr_scheduler_type="cosine",
    warmup_ratio=0.03,
    bf16=True,
    logging_steps=10,
    eval_strategy="steps",
    eval_steps=100,
    save_steps=200,
    load_best_model_at_end=True,
)

# 5. 训练
trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"],
    eval_dataset=dataset["test"],
    dataset_text_field="text",
    max_seq_length=2048,
)
trainer.train()

# 6. 保存 adapter
model.save_pretrained("./lora-adapter")
tokenizer.save_pretrained("./lora-adapter")
```

## A.5 QLoRA（4-bit 量化 + LoRA）

```python
from transformers import BitsAndBytesConfig

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
)

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    quantization_config=bnb_config,
    device_map="auto",
)

# 后续 LoRA 配置与训练代码同 A.4
# 注意：QLoRA 学习率通常比纯 LoRA 高，推荐 5e-4 ~ 1e-3
```

## A.6 DoRA（Weight-Decomposed LoRA）

比标准 LoRA 质量更好，适合质量优先场景。显存多约 10%。

```python
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
    use_dora=True,     # 启用 DoRA
    lora_dropout=0.05,
)
```

## A.7 AdaLoRA（自适应 Rank）

自动根据每层重要性调整 rank，免去手动调参。

```python
from peft import AdaLoraConfig

config = AdaLoraConfig(
    r=16,
    target_r=8,        # 最终平均 rank
    init_r=16,         # 初始 rank
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
)
```

## A.8 显存需求速查

| GPU | 显存 | 量化 | 最大模型 | 批次大小 |
|-----|------|------|---------|---------|
| RTX 3090/4090 | 24GB | QLoRA 4-bit | 70B | 1-2 |
| A100 | 40GB | LoRA 8-bit | 70B | 4-8 |
| A100 | 80GB | LoRA 16-bit | 70B | 8-16 |
| 2× A100 | 160GB | LoRA 16-bit | 70B+ | 16+ |

## A.9 Adapter 合并部署

```python
from peft import PeftModel

base = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.bfloat16)
merged = PeftModel.from_pretrained(base, "./lora-adapter").merge_and_unload()
merged.save_pretrained("./merged-model")
tokenizer.save_pretrained("./merged-model")
```

## A.10 数据集准备

### 数据格式（推荐 Alpaca-style JSONL）

```json
{"instruction": "翻译为英文", "input": "你好世界", "output": "Hello World"}
{"instruction": "总结下文", "input": "长文本...", "output": "摘要..."}
```

### 质量检查清单

```python
class DatasetValidator:
    def validate(self, data):
        issues = {"empty": 0, "duplicates": 0, "outliers": 0}
        texts = [d.get("output", "") for d in data]
        for t in texts:
            if not t.strip():
                issues["empty"] += 1
        issues["duplicates"] = len(texts) - len(set(texts))
        lengths = [len(t.split()) for t in texts]
        mean_l = sum(lengths) / max(len(lengths), 1)
        issues["outliers"] = sum(1 for l in lengths if l > mean_l * 3)
        return issues
```

### 数据拆分

```python
from sklearn.model_selection import train_test_split

train, eval_test = train_test_split(data, test_size=0.2, random_state=42)
eval_ds, test_ds = train_test_split(eval_test, test_size=0.5, random_state=42)
```

## A.11 超参数调优

| 参数 | 推荐起点 | 调优方向 |
|------|---------|---------|
| learning_rate | LoRA: 2e-4, QLoRA: 5e-4 | 不收敛→调高；loss震荡→调低 |
| warmup_ratio | 0.03 | 大数据集可降到0.01 |
| batch_size (有效) | 16-32 | GPU不够靠 gradient_accumulation |
| epochs | 3 | 小数据集(<500)→5-10；过拟合→早停 |
| lr_scheduler | cosine | linear也可，cosine更稳 |
| weight_decay | 0.01 | 过拟合→调到0.05 |
| max_seq_length | 2048 | 长文本任务→4096或8192 |

## A.12 评估

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

def evaluate_perplexity(model, tokenizer, test_dataset):
    model.eval()
    total_loss = 0
    total_tokens = 0
    with torch.no_grad():
        for sample in test_dataset:
            inputs = tokenizer(sample["text"], return_tensors="pt", truncation=True, max_length=2048)
            outputs = model(**inputs, labels=inputs["input_ids"])
            total_loss += outputs.loss.item() * inputs["input_ids"].shape[1]
            total_tokens += inputs["input_ids"].shape[1]
    return torch.exp(torch.tensor(total_loss / total_tokens)).item()
```

## A.13 排错手册

| 问题 | 原因 | 修复 |
|------|------|------|
| `trainable params: 0` | target_modules 不匹配模型架构 | 打印 `model.config.model_type` 确认正确模块名 |
| OOM (显存溢出) | 模型/rank/批次太大 | 降 rank→8、用 QLoRA、减 batch_size、target 更少模块 |
| Loss 不下降 | 学习率太低或数据有问题 | 提高 lr、检查数据格式、确认 warmup |
| Loss 震荡 | 学习率太高 | 降 lr、加 warmup、加 gradient clipping |
| 微调后效果不如基座 | 过拟合/数据集太小/rank太低 | 加数据、升 rank、加 dropout、早停 |
| QLoRA merge 报错 | dtype 不匹配 | merge 前 `model.float()` |
| PEFT 版本冲突 | `use_dora` 等属性不存在 | `pip install peft>=0.13.0` |

## A.14 LLaMA-Factory（WebUI 微调）

适用场景：不想手写代码，WebUI 点选式微调。

**核心能力：** 100+ 模型支持、2/3/4/5/6/8-bit QLoRA、多模态、LoRA/Full/SFT/DPO/RLHF

**快速启动：**
```bash
git clone https://github.com/hiyouga/LLaMA-Factory.git
cd LLaMA-Factory
pip install -e ".[torch,metrics]"
llamafactory-cli webui
```

WebUI 流程：选择模型 → 上传数据集 → 配置 LoRA → 点击训练 → 导出合并

## A.15 铁律

### 必须做
- 训练前校验数据集质量（空值/重复/长度异常）
- 大模型（>7B）只用 PEFT，不走全量微调
- 监控 train/val loss 曲线，发现过拟合立即早停
- 记录完整超参数配置和数据集版本
- 始终启用 learning rate warmup

### 绝对不能做
- 跳过数据质量检查直接训练
- 小数据集上不做正则化（dropout + weight decay）
- merge 不兼容的 adapter（rank、base model、target_modules 不同）
- 部署前不做 held-out 评估和延迟压测

---

# Part B：Stable Diffusion LoRA 模型

## B.1 什么是 SD LoRA

在 Stable Diffusion 生态中，LoRA（Low-Rank Adaptation）是一种轻量微调模型（.safetensors 格式，通常 10-300MB）。它不改变底模（base model），而是旁路注入特定风格、角色、服饰、姿势或概念。

**类比：** 底模 = 原味食材 | LoRA = 调味料

## B.2 获取 LoRA 模型 — Civitai

**Civitai（C站）** 是全球最大的 SD 模型分享平台：https://civitai.com

搜索关键词示例：
- 角色：`genshin`, `anime character`, `realistic portrait`
- 风格：`ink wash`, `cyberpunk`, `oil painting`, `line art`
- 概念：`mecha`, `watercolor`, `flat illustration`

下载后放入对应目录：
- SD WebUI：`models/Lora/`
- ComfyUI：`models/loras/`

## B.3 SD WebUI 中使用 LoRA

1. 将 `.safetensors` 文件放入 `stable-diffusion-webui/models/Lora/`
2. 点击 WebUI 的 "Show Extra Networks" → "Lora" 标签
3. 点击目标 LoRA 卡片自动插入提示词
4. 格式：`<lora:模型文件名:权重>`

**权重建议：**
- 默认权重 1.0，但多数 LoRA 最佳在 0.6~0.85
- 过高（>1.2）→ 画面崩坏/过曝
- 过低（<0.4）→ 效果微弱
- 参考作者说明页的最佳权重

**触发词：** 部分 LoRA 需要触发词才能激活，查看 Civitai 页面的 `Trigger Words` 字段。

## B.4 LoRA 分层控制（Block Weight）

精确控制 LoRA 在不同 UNet 层的影响力（需安装 `sd-webui-lora-block-weight` 扩展）。

```
<lora:model:1:lbw=1,1,1,1,0,0,0,0,1,1,1,1,1,1,1,1,1>
```
- 前4个值影响编码层（构图/姿势）
- 中间值影响中间层（细节/质感）
- 后9个值影响解码层（风格/纹理）

## B.5 ComfyUI 中使用 LoRA

在节点图中插入 `Load LoRA` 节点，连接在 Load Checkpoint 和 CLIP/KSampler 之间。

```
Load Checkpoint → Load LoRA → CLIP Text Encode → KSampler → VAE Decode → Save Image
```

## B.6 Kohya SS — 训练自己的 SD LoRA

### 安装 Kohya SS

```bash
git clone https://github.com/bmaltais/kohya_ss.git
cd kohya_ss
# Windows: 运行 setup.bat
# Linux/Mac: ./setup.sh
python gui.ps1  # 或 python kohya_gui.py
```

### 训练流程

1. **准备数据集**
   - 10-30 张高质量图片（角色/风格训练）
   - 统一分辨率（512×512 或 768×768）
   - 放在 `dataset/` 下，按概念分子文件夹：`dataset/1_my_character/`

2. **打标（Captioning）**
   - Kohya SS 内置 BLIP/WD14 自动打标
   - 或手动写 `.txt` 同文件名标签
   - 角色训练：保留角色特征词 + 触发词
   - 风格训练：详细描述画面内容

3. **配置训练参数（Kohya SS GUI）**
   - Source Model：选 SD 1.5 或 SDXL 底模
   - LoRA type：标准 LoRA / LoCon / LyCORIS
   - Network Rank (Dim)：角色 32-64，风格 16-32
   - Network Alpha：通常 = Dim 或 Dim/2
   - Learning Rate：1e-4（SD1.5）/ 5e-5（SDXL）
   - Epochs：10-20
   - Batch Size：1-4
   - Optimizer：AdamW8bit
   - LR Scheduler：cosine

4. **开始训练**
   - 点击 Train，监控 loss 下降趋势
   - Loss 在 0.08-0.12 区间通常效果最好
   - 训练完成后在 `output/` 下找 `.safetensors` 文件

### Kohya SS 关键参数速查

| 参数 | 角色 LoRA | 风格 LoRA |
|------|----------|----------|
| Network Rank | 32-64 | 16-32 |
| Network Alpha | 16-32 | 8-16 |
| Learning Rate | 1e-4 | 5e-5 |
| Epochs | 10-15 | 15-20 |
| 图片数量 | 15-30 | 30-50+ |
| 重复次数 | 5-10 | 1-3 |

## B.7 LyCORIS — LoRA 增强版

LyCORIS 是 LoRA 的超集，能调整 26 层网络（LoRA 仅 17 层），表现力更强。Kohya SS 中选择 `LyCORIS/LoCon` 即可。使用方式与 LoRA 完全相同。

---

# Part C：路由决策树

```
用户说 LoRA/微调 →
  ├─ 提到 LLM/大模型/LLaMA/Qwen/训练 →
  │   ├─ 想用 WebUI → 跳 A.14 LLaMA-Factory
  │   ├─ 显存紧张 → 跳 A.5 QLoRA + A.8 显存表
  │   ├─ 追求质量 → 跳 A.6 DoRA
  │   ├─ 不想调 rank → 跳 A.7 AdaLoRA
  │   ├─ 部署上线 → 跳 A.9 merge
  │   ├─ 报错了 → 跳 A.13 排错
  │   └─ 默认 → 跳 A.4 标准 LoRA 代码
  ├─ 提到 SD/Stable Diffusion/绘图/AI绘画/Kohya/Civitai →
  │   ├─ 下载别人的 LoRA → 跳 B.2-B.5
  │   ├─ 自己训练 → 跳 B.6 Kohya SS
  │   └─ 调权重/分层 → 跳 B.3-B.4
  └─ 不确定 → 询问是大模型微调还是AI绘图LoRA
```

---

## 依赖项

### Part A
```
torch>=2.0.0
transformers>=4.45.0
peft>=0.13.0
datasets>=2.14
trl>=0.9.0
bitsandbytes>=0.43.0
accelerate>=0.28.0
scikit-learn>=1.3
```

### Part B
```
Kohya SS（独立环境，建议 venv）
SD WebUI 或 ComfyUI
```

---

> 本 skill 融合自 openclaw/peft-fine-tuning（rank表/排错）、Jeffallan/fine-tuning-expert（全流程/模板）、qodex-ai/llm-fine-tuning-guide（数据/评估）、以及原创 SD LoRA 部分。一个 skill，LoRA 全栈。
