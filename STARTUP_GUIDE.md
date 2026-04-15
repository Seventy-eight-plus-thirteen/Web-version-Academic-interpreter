# Paper-to-PPT 项目启动指南

本指南详细介绍如何搭建和启动 Paper-to-PPT 学术论文智能解析器项目。

## 项目概述

Paper-to-PPT 是一个基于 AI 的学术论文解析工具，支持 PDF 解析、笔记生成、思维导图生成和 PPT 生成。

- **后端**：FastAPI + Python
- **前端**：Vue 3 + TypeScript
- **核心功能**：PDF 解析、笔记生成、思维导图生成、PPT 生成、RAG 支持

## 系统要求

- **操作系统**：Windows 10/11、macOS、Linux
- **Python**：3.8 或更高版本
- **Node.js**：16.0 或更高版本（用于前端构建）
- **内存**：至少 4GB RAM（推荐 8GB 以上）
- **存储空间**：至少 1GB 可用空间

## 安装步骤

### 1. 克隆仓库

```bash
git clone https://github.com/yourusername/paper-to-ppt.git
cd paper-to-ppt
```

### 2. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 3. 安装前端依赖（可选）

如果需要修改前端代码或重新构建前端，需要安装前端依赖：

```bash
cd frontend
npm install
```

### 4. 构建前端项目（可选）

如果修改了前端代码，需要重新构建：

```bash
cd frontend
npm run build
```

构建完成后，前端产物会被复制到 `static/` 目录。

### 5. 配置 API 密钥

项目需要配置 LLM 提供商的 API 密钥才能正常工作。

1. 复制配置文件示例：
   ```bash
   cp storage/config/config.ini.example storage/config/config.ini
   ```

2. 编辑 `storage/config/config.ini` 文件，配置各模块的 LLM 提供商：
   ```ini
   [note_generator]
   provider = zhipu  # 可选：openai, anthropic, zhipu, baidu, alibaba, deepseek, kimi
   model = glm-4-flash

   [mindmap_generator]
   provider = zhipu
   model = glm-4-flash

   [rag_builder]
   provider = zhipu
   model = glm-4-flash

   [ocr]
   provider = local  # 可选：local, zhipu
   ```

3. API 密钥配置：
   - **Windows**：使用 Windows Credential Manager 存储 API 密钥
   - **macOS**：使用 Keychain 存储 API 密钥
   - **Linux**：使用 Secret Service API 存储 API 密钥

   首次启动应用时，会提示输入 API 密钥。

## 启动项目

### 启动 FastAPI 服务器

在项目根目录执行：

```bash
python main.py
```

服务器将在 `http://localhost:8001` 启动。

### 访问应用

打开浏览器，访问：
- **Web 界面**：`http://localhost:8001`
- **API 文档**：`http://localhost:8001/docs`
- **健康检查**：`http://localhost:8001/health`

## 项目结构

```
paper-to-ppt/
├── api/                # API 路由
│   ├── config.py       # 配置管理
│   ├── mindmap.py      # 思维导图 API
│   ├── note.py         # 笔记 API
│   ├── pdf.py          # PDF 处理 API
│   └── ppt.py          # PPT 生成 API
├── core/               # 核心功能模块
│   ├── pdf_parser.py          # PDF 解析
│   ├── zhipu_pdf_parser.py    # 智谱 OCR 解析
│   ├── note_generator_kimi.py # 笔记生成
│   ├── mindmap_generator.py   # 思维导图生成
│   ├── ppt_generator.py       # PPT 生成
│   └── rag_builder.py         # RAG 构建
├── llm/                # LLM 提供商接口
│   ├── base.py         # 基础接口
│   ├── factory.py      # 提供商工厂
│   └── *_provider.py   # 各提供商实现
├── models/             # 数据模型
│   ├── config.py       # 配置模型
│   └── paper.py        # 论文模型
├── frontend/           # 前端项目
│   ├── src/            # 前端源码
│   ├── public/         # 公共资源
│   └── dist/           # 构建产物
├── outputs/            # 输出文件目录
│   ├── mindmaps/       # 生成的思维导图
│   └── ppts/           # 生成的 PPT
├── static/             # 静态文件目录（前端构建产物）
├── main.py            # 应用入口
├── launcher.py        # 启动器
└── requirements.txt   # 依赖列表
```

## 核心功能说明

### 1. PDF 解析
- 支持本地解析和 OCR 识别
- 提取论文标题、作者、摘要和正文内容

### 2. 笔记生成
- 自动生成中文 Wiki 风格笔记
- 支持多种 LLM 提供商

### 3. 思维导图生成
- 生成 Markmap 格式交互式思维导图
- 支持直接在浏览器中打开查看

### 4. PPT 生成
- 集成 Kimi PPT 助手
- 自动生成演示文稿

### 5. RAG 支持
- 构建论文知识库
- 支持问答检索

## 常见问题

### 1. 端口 8001 被占用

如果端口 8001 被占用，可以修改 `main.py` 文件中的端口配置：

```python
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

或者在启动前释放端口：

```bash
# macOS/Linux
lsof -ti :8001 | xargs -r kill -9

# Windows
netstat -ano | findstr :8001
taskkill /PID <PID> /F
```

### 2. 前端页面无法访问

- 确保前端已构建：`cd frontend && npm run build`
- 检查 `static/` 目录是否存在前端构建产物
- 检查服务器是否正常运行：`http://localhost:8001/health`

### 3. API 密钥配置错误

- 确保在首次启动时正确输入 API 密钥
- 检查系统密钥管理器中是否正确存储了 API 密钥
- 验证 API 密钥是否有效

### 4. 思维导图预览空白

- 检查生成的思维导图文件是否存在：`outputs/mindmaps/`
- 确保网络连接正常，能够加载 CDN 资源
- 尝试直接访问思维导图文件：`http://localhost:8001/outputs/mindmaps/[文件名].html`

## 故障排查

1. **查看服务器日志**：启动服务器时会在控制台输出日志
2. **检查 API 文档**：访问 `http://localhost:8001/docs` 测试 API 接口
3. **检查浏览器控制台**：查看前端是否有错误信息
4. **检查输出目录**：查看生成的文件是否存在

## 联系与支持

如果遇到问题，请联系项目维护者或查看项目文档。

---

**注意**：本项目需要有效的 LLM API 密钥才能正常工作。请确保在使用前配置好 API 密钥。