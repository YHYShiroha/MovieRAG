"""
基于 Streamlit 的WEB上传服务
"""

import streamlit as st
from knowledge_base import KnowledgeBaseService

# 添加网页标题
st.title("知识库更新服务")

# file_uploader
upload_file = st.file_uploader(
    "请上传csv文件或txt文件",    # 上传提示文本
    type=['csv', 'txt'],    # 仅接受csv和txt格式的文件
    accept_multiple_files=False,    # 不接受多文件上传
)

# 初始化知识库服务实例，并存储在 session_state 中，以便在不同交互中保持状态
# streamlit 会在每次交互时重新运行脚本，所以需要使用 session_state 来保持状态
if "service" not in st.session_state:
    st.session_state.service = KnowledgeBaseService()

if upload_file is not None :
    # 提取文件信息
    file_name = upload_file.name
    file_type = upload_file.type
    file_size = upload_file.size / 1024 # KB
    st.subheader(f"文件名：{file_name}")
    st.write(f"格式：{file_type} | 大小：{file_size:.2f} KB")

    # get_value -> bytes -> decode('utf-8')
    text_bytes = upload_file.getvalue()
    
    with st.spinner("正在上传并处理文件..."): # 显示加载动画
        # 调用知识库服务的处理方法
        result = st.session_state["service"].upload_by_bytes(text_bytes, file_name)
        st.write(result)