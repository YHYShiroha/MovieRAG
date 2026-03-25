from rag import RagService
import config_data as config
import streamlit as st

# 添加网页标题
st.title("知识库问答服务")
st.divider() # 添加分割线

# 历史消息
if "message" not in st.session_state:
    st.session_state["message"] = [{"role": "assistant", "content": "您好！请问有什么可以帮助您的吗？"}]

# rag
if "rag" not in st.session_state:
    st.session_state["rag"] = RagService()

for msg in st.session_state["message"]:
    st.chat_message(msg["role"]).write(msg["content"])  # 根据消息角色显示不同的消息样式

# 在页面最下方添加输入框
user_input = st.chat_input("请输入您的问题...")  # 输入提示文本

if user_input:
    # 在页面输出用户输入的内容
    st.chat_message("user").write(user_input)
    st.session_state["message"].append({"role": "user", "content": user_input})  # 将用户输入添加到消息历史中

    with st.spinner("AI思考中..."):
        # 调用RAG服务获取回答
        result_stream = st.session_state["rag"].chain.stream({"input": user_input}, config.session_config)
        result = st.chat_message("assistant").write_stream(result_stream)
        st.session_state["message"].append({"role": "assistant", "content": result})
        