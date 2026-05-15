# 暖心驿站 (Warm Heart Station)

AI 心理健康助手，基于 Gradio 和 Camel-AI 多智能体框架构建的心理咨询系统，面向大学生群体，提供心理健康支持和情绪管理服务。

![项目需求](./resources/project-requirements.png)

## 功能列表

1. **用户管理**：用户登录、注册、个人信息管理、管理员面板
2. **AI 对话**：基于 Camel-AI RolePlaying 的多智能体心理咨询对话
3. **情绪系统**：情绪识别分析、情绪记录管理、情绪趋势可视化
4. **心理评估**：SAS 焦虑自评量表、评估结果管理
5. **放松训练**：呼吸放松、渐进性肌肉放松、正念冥想指导
6. **情绪日记**：情绪日记记录、日记历史管理
7. **统计分析**：情绪分布统计、评估结果统计、使用数据分析

## 界面预览

![登录注册](./resources/login-register.png)

![对话系统](./resources/dialogue-system.png)

## 环境安装

1. 基础环境：Python 3.10+

2. 安装 UV
```shell
pip install uv
```

3. 安装 Python 依赖
```shell
uv sync --python 3.10 --all-extras
```

4. 激活虚拟环境
```shell
# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate
```

## 配置

在 `conf/service_conf.yaml` 中配置 LLM 和管理员信息：

```yaml
llm:
  model_type: 'deepseek-v4-pro'
  model_url: 'https://api.deepseek.com'
  api_key: ''  # 通过 LLM_API_KEY 环境变量设置

admin:
  username: 'admin'
  password: ''  # 通过 ADMIN_PASSWORD 环境变量设置
  name_nick: '系统管理员'
```

在项目根目录创建 `.env` 文件：

```env
LLM_API_KEY=your-api-key
ADMIN_PASSWORD=your-admin-password
```

## 启动项目

```shell
python app.py
```

访问地址：http://127.0.0.1:7860

## Docker 部署

```shell
docker build -t warm-heart-station:v1.0 .
docker run -p 7860:7860 --name warm-heart-station warm-heart-station:v1.0
```

## 技术栈

- **前端**：Gradio 5.x
- **AI 框架**：Camel-AI 0.2.x (RolePlaying 多智能体)
- **LLM**：DeepSeek API (兼容 OpenAI 接口)
- **数据库**：SQLite + Peewee ORM
- **可视化**：Matplotlib
- **语言**：Python 3.10+

## 致谢

本项目基于 [Datawhale 暖心驿站](https://github.com/Relph1119/nuan-xin-yi-zhan) 项目二次开发，感谢原作者的贡献。
