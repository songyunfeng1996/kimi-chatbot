# Kimi 对话机器人

基于 Moonshot AI (Kimi) API 的命令行对话机器人，支持多轮对话、流式输出、上下文记忆。

## 功能特性

- 多轮对话，自动保持上下文
- 流式输出，实时显示回复
- 支持 moonshot-v1-8k / 32k / 128k 模型切换
- 支持自定义系统提示词
- 对话历史查看与清除

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

从 [Moonshot AI 开放平台](https://platform.moonshot.cn) 获取 API Key，然后通过以下任一方式配置：

**方式一：环境变量（推荐）**

```bash
export KIMI_API_KEY="your-api-key-here"
```

**方式二：启动时输入**

直接运行程序，程序会提示你输入 API Key。

### 3. 启动对话

```bash
python main.py
```

## 可用命令

| 命令 | 说明 |
|------|------|
| `/help` | 显示帮助信息 |
| `/clear` | 清除对话历史，开始新对话 |
| `/history` | 显示当前对话历史 |
| `/model` | 切换模型 |
| `/system <提示词>` | 修改系统提示词 |
| `/exit` | 退出程序 |

## 模型说明

| 模型 | 上下文长度 | 说明 |
|------|-----------|------|
| moonshot-v1-8k | 8K tokens | 适合短对话，速度最快 |
| moonshot-v1-32k | 32K tokens | 适合中等长度对话 |
| moonshot-v1-128k | 128K tokens | 适合超长文档分析 |
