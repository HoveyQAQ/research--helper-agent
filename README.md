# Research Agent

本地科研 agent 第一版：先做“论文/代码侦察 + 实验计划”，默认不自动训练、不改核心代码、不下载大数据。

它适合你在一个月 API 额度窗口里高强度使用：

- 自动整理候选论文和代码
- 按主题相关性、近期程度、是否有代码排序
- 生成可审计 Markdown 报告
- 生成 baseline 复现实验计划
- 使用小米 MiMo/OpenAI-compatible API 做额外分析
- 对训练类命令加 `--approve-run` 安全门

## 快速开始

```bash
cd /Users/hovey/Documents/research-agent
python3 -m unittest discover -s tests -v
python3 run_agent.py scout --topic "light field super resolution mamba" --with-llm
python3 run_agent.py plan-experiment --topic "light field super resolution mamba"
```

报告会写到 `reports/`，实验计划会写到 `experiments/experiment-plan.md`。

## 接入小米 MiMo API

```bash
cp .env.example .env
```

然后编辑 `.env`：

```bash
XIAOMI_API_KEY="你的 sk-... key"
XIAOMI_BASE_URL=https://api.xiaomimimo.com/v1
XIAOMI_MODEL=mimo-v2.5-pro
```

运行：

```bash
python3 run_agent.py scout \
  --topic "light field super resolution mamba" \
  --keywords "light field,super resolution,mamba,psnr,ssim" \
  --with-llm
```

程序会自动读取项目根目录的 `.env`。如果你同时在终端里 `export XIAOMI_API_KEY=...`，终端环境变量会优先于 `.env`。

没有 API key 时，项目仍然可以用本地规则跑侦察和报告，只是不会调用 MiMo 做额外分析。

## 安全门

默认阻止训练类命令：

```bash
python3 run_agent.py run-command "python train.py --epochs 100"
```

显式批准后才允许：

```bash
python3 run_agent.py run-command "python train.py --epochs 1" --approve-run
```

当前版本只评估命令是否允许，不会真正执行命令。后续可以把它扩展为受控执行器。

## 一个月使用建议

第 1 周：用 `scout` 每天生成一个方向报告，快速筛掉不可复现论文。  
第 2 周：用 `plan-experiment` 固定 1-2 个 baseline。  
第 3 周：围绕 baseline 设计小改动和消融实验。  
第 4 周：把报告、实验记录和分析整理成组会材料或论文初稿。

## 下一步扩展

- 改进 GitHub 代码搜索的相关性评分和官方代码识别
- 加 GitHub 仓库检查器，自动读取 README、requirements、训练脚本
- 加 PDF 摘要和文献卡片
- 加 Docker/conda 沙箱中的受控训练执行
- 加实验结果表格和周报生成

## 真实检索示例

```bash
python3 run_agent.py scout \
  --topic "light field super resolution" \
  --keywords "light field,super resolution,psnr,ssim,angular,spatial,epipolar" \
  --max-papers 30 \
  --max-repos 10 \
  --with-llm

python3 run_agent.py scout \
  --topic "mamba image super resolution" \
  --keywords "mamba,super resolution,image restoration,state space,psnr,ssim" \
  --max-papers 30 \
  --max-repos 10 \
  --with-llm

python3 run_agent.py scout \
  --topic "joint source channel coding deep learning wireless" \
  --keywords "joint source channel,coding,deep learning,wireless,channel,semantic communication,autoencoder" \
  --max-papers 30 \
  --max-repos 10 \
  --with-llm
```

当前真实检索源包括 arXiv、OpenAlex、Semantic Scholar 和 GitHub。网络源可能限流；程序会保留可用源的结果，并在报告的 `Source note` 中说明来源。
