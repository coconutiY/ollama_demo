# Ollama Demo FastAPI 项目

## 项目简介

这是一个基于 FastAPI 框架的后端项目，集成了 Ollama 大模型 API 的调用功能。本项目提供了完整的用户认证、权限管理、系统管理、日志记录等基础功能，并且准备与 Ollama 本地大语言模型进行集成。

## 主要特性

- **FastAPI 框架**：利用 FastAPI 高性能、易于使用的特性构建 API
- **Ollama 集成**：支持调用本地运行的 Ollama 大模型服务
- **完整的权限管理**：基于 JWT 的用户认证与授权系统
- **系统管理功能**：提供系统配置、字典管理等基础功能
- **日志管理**：详细记录系统操作、请求日志
- **文件上传**：支持文件上传到阿里云 OSS
- **数据库支持**：支持 MySQL、Redis、MongoDB 等多种数据库
- **短信服务**：集成阿里云短信服务

## 项目结构

```
.
├── alembic/              # 数据库迁移相关文件
├── application/          # 应用配置目录
│   ├── config/           # 不同环境的配置
│   ├── setting.py        # 应用主配置文件
│   └── urls.py           # 全局路由配置
├── apps/                 # 应用模块
│   └── modules/          # 业务模块
│       ├── auth/         # 认证与权限模块
│       ├── record/       # 日志记录模块
│       └── system/       # 系统管理模块
├── core/                 # 核心功能
│   ├── docs/             # API 文档配置
│   ├── event/            # 事件处理
│   └── exception/        # 全局异常处理
├── crud/                 # 数据库 CRUD 操作
├── db/                   # 数据库相关
├── logs/                 # 日志文件
├── scripts/              # 脚本工具
├── static/               # 静态资源
├── utils/                # 工具函数
└── main.py               # 应用入口文件
```

## 技术栈

- **FastAPI**: 高性能的 Python Web 框架
- **SQLAlchemy**: ORM 数据库操作
- **Alembic**: 数据库迁移工具
- **Redis**: 缓存与消息队列
- **MongoDB**: 日志与文档存储
- **JWT**: 用户认证
- **Ollama**: 本地大语言模型服务
- **阿里云 OSS**: 文件存储
- **阿里云短信服务**: 短信验证码

## 环境要求

- Python 3.8+
- MySQL/MariaDB
- Redis (可选)
- MongoDB (可选)
- Ollama 本地服务

## 安装与运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置数据库

根据你的环境修改 `application/config` 目录下的配置文件：
- 开发环境: `development.py`
- 生产环境: `production.py`

### 3. 数据库迁移

```bash
# 初始化开发环境
python main.py init dev

# 初始化生产环境
python main.py init pro

# 更新数据库表结构
python main.py migrate
```

### 4. 运行服务

```bash
# 开发环境运行
python main.py run --host 0.0.0.0 --port 9000
```

## Ollama 集成

该项目已配置好与 Ollama 本地服务的集成，默认连接地址为 `http://localhost:11434/v1/completions`。要使用此功能：

1. 确保在本地安装并运行了 Ollama 服务
2. 调用相应的 API 即可与 Ollama 模型进行交互

## API 文档

启动服务后，可通过浏览器访问交互式 API 文档：

- 访问地址: `http://localhost:9000/docs`

## 项目创建与扩展

要创建新的应用模块，可以使用内置的脚本：

```bash
python main.py init-app modules/your_app_name
```

## 许可证

[MIT](LICENSE) 