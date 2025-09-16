# BG3 Expert Assistant - 博德之门3专家助手

🎮 一个基于AI的《博德之门3》智能问答助手，帮助玩家获取游戏内物品、角色、对话选择等信息，避免剧透并提供个性化建议。

---

## 🧠 项目简介

本项目使用 [Streamlit](https://streamlit.io/) 构建前端界面，结合 [LangChain](https://www.langchain.com/) 和 [SiliconFlow](https://www.siliconflow.cn/) 提供的大语言模型服务，打造一个可交互的《博德之门3》知识问答系统。它能记住你的游戏进度，并据此给出定制化的回答。

---

## 🚀 如何运行

### 环境要求

- Python >= 3.9
- `.env` 文件中配置好 SiliconFlow API Key：
  ```
  SILICONFLOW_API_KEY=your_api_key_here
  ```

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动应用

```bash
streamlit run app.py
```

浏览器将自动打开页面，输入与《博德之门3》相关的问题即可开始交互。

---

## ⚙️ 功能说明

- 自动记忆用户的游戏状态（如角色职业、关键选择等）
- 智能识别问题类型（物品/角色/对话选项等），结构化输出答案
- 调用搜索引擎获取最新信息以保证准确性
- 避免剧透，根据用户当前进度提供合适的信息

---

## 📁 项目结构

```
bg3-assistant/
├── app.py              # 主程序入口
├── tools/
│   ├── web_search.py   # 网络搜索工具
│   └── memory_tool.py  # 用户记忆读写工具
├── .env                # 环境变量配置文件
└── requirements.txt    # Python依赖列表
```

---

## 🛠️ 开发提示

你可以通过扩展 `tools/` 目录下的工具模块来增强助手能力，例如添加存档分析、路线规划等功能。

---
