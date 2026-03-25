# MovieRAG 项目说明

## 项目简介
MovieRAG 是一个基于 RAG（Retrieval-Augmented Generation）技术的智能问答系统，旨在通过知识库和聊天模型的结合，为用户提供电影相关信息的智能检索与回答服务。

## 功能特性
- **知识库构建**：支持 CSV 和 TXT 文件的上传，自动向量化并存储到知识库中。
- **智能问答**：结合知识库和聊天模型，提供电影相关信息的精准回答。
- **高效检索**：基于向量数据库，快速检索与用户查询相关的内容。
- **持久化存储**：支持会话消息的文件系统存储，便于历史记录管理。
- **用户友好**：提供基于 Streamlit 的 Web 界面，简化操作流程。
- **安全性**：通过 MD5 校验避免重复处理文件，确保数据一致性。

## 代码结构说明
### `app_file_uploader.py`
- **作用**: 基于 Streamlit 的 Web 上传服务，提供知识库更新的用户界面。
- **主要功能**:
    - 支持 CSV 和 TXT 文件的上传。
    - 显示文件信息（如文件名、格式、大小）。
    - 调用 `KnowledgeBaseService` 将上传的文件处理并存储到知识库中。

### `app_qa.py`
- **作用**: 基于 Streamlit 的问答服务，提供用户查询电影相关信息的界面。
- **主要功能**:
    - 接收用户输入的查询问题。
    - 调用 RAG 服务类，结合知识库和聊天模型生成回答。
    - 显示查询结果和相关信息。

### `rag.py`
- **作用**: 实现在线流程的 RAG 服务类，负责将用户输入与知识库检索结果结合，通过提示模板和聊天模型生成最终回答。
- **主要功能**:
    - 初始化向量服务、提示模板和聊天模型。
    - 构建执行链，支持用户输入、检索、提示模板和聊天模型的组合。
    - 支持消息历史功能，增强上下文理解能力。

### `vector_stores.py`
- **作用**: 提供向量存储服务，支持用户输入文本的向量化与检索功能。
- **主要功能**:
    - 初始化向量存储实例（Chroma 数据库）。
    - 提供检索器对象，用于从向量数据库中检索相关内容。

### `file_history_store.py`
- **作用**: 实现基于文件系统的会话消息持久化存储。
- **主要功能**:
    - 存储和读取会话消息历史。
    - 支持消息的新增、清空等操作。
    - 提供会话历史的文件存储路径管理。

### `knowledge_base.py`
- **作用**: 提供知识库服务，支持知识的向量化与存储功能。
- **主要功能**:
    - 通过文件上传接口，将文本或 CSV 文件向量化并存储到向量数据库中。
    - 支持文件的分割处理（如文本分块）。
    - 提供文件存储路径管理和 MD5 校验，避免重复处理。

## 环境配置
在运行项目之前，请确保已正确配置 `.env` 文件。以下是 `.env` 文件中需要配置的关键项：
```plaintext
# DASHSCOPE
DASHSCOPE_API_KEY=""
```
**注意**：`.env` 文件包含敏感信息，切勿上传到 GitHub 或其他公共代码仓库。

## 安装与运行
1. 克隆项目到本地：
    ```bash
    git clone https://github.com/YHYShiroha/MovieRAG.git
    ```
2. 安装依赖：
     ```bash
     pip install -r requirements.txt
     ```
3. 配置 `.env` 文件。
4. 启动 Streamlit 文件上传服务：
     ```bash
     streamlit run app_file_uploader.py
     ```
5. 使用 Streamlit RAG 服务：
     ```bash
     streamlit run app_qa.py
     ```

## 注意事项
- 确保配置文件 `config_data` 中的参数正确，包括 API Key 和数据库路径。
- 上传的文件需为 CSV 或 TXT 格式，且内容需符合知识库构建要求。

## 数据集
- **来源**: [全球电影评分数据集](https://www.cnopendata.com/data/m/global/movie-rating.html)
- **用途**: 用于构建知识库，为用户提供电影相关信息的检索服务。

## 鸣谢
本项目基于黑马程序员的项目课程视频实现：[黑马程序员大模型RAG与Agent智能体项目实战教程，基于主流的LangChain技术从大模型提示词到实战项目](https://www.bilibili.com/video/BV1yjz5BLEoY/?p=67&share_source=copy_web&vd_source=bcd772d0e8bc73cadc0ce2fc92dffa55)。特别感谢黑马程序员提供的优质教程资源。
特别感谢黑马程序员提供的优质教程资源，以及数据集的制作者。

## 其他
关于本项目的更多内容，请见我的个人博客：
https://blog.yhyshiroha.cn/article/project-1