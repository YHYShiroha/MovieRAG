"""
在线流程RAG服务类
"""
from vector_stores import VectorStoreService
from langchain_community.embeddings.dashscope import DashScopeEmbeddings
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnableWithMessageHistory
from utils.tools import Tools
from file_history_store import get_message_history
import config_data as config

class RagService(object):
    def __init__(self):
        """
        在线流程RAG服务类，包含对用户输入文本的向量化与检索返回功能，并将检索结果与提示模板和聊天模型结合形成最终的执行链
        Args:
            vector_service (VectorStoreService): 在线流程知识库服务类的实例，提供文本向量化与检索功能
            prompt_template (ChatPromptTemplate): 提示模板的实例，提供将用户输入与检索结果结合的功能
            chat_model (ChatTongyi): 聊天模型的实例，提供根据提示模板生成回答的功能
        """
        self.vector_service = VectorStoreService(
            embedding_model=DashScopeEmbeddings(
                model=config.embedding_model_name,
                dashscope_api_key=Tools.load_api_key("DASHSCOPE_API_KEY"),
            )
        )
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", "你是一位电影知识达人，根据用户的提问和你从知识库中检索到的相关信息，给出准确且详细的回答。"
                "知识库检索到的信息如下：{retriever}"),
                ("system", "同时，用户的历史对话记录如下："),
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
            ]
        )
        self.chat_model = ChatTongyi(
            model=config.chat_model_name,
            api_key=Tools.load_api_key("DASHSCOPE_API_KEY"),
        )
        self.chain = self.__get_chain()
    
    def __get_chain(self):
        """
        获取最终的执行链
        用户输入(带历史记录) -> 检索(组合检索信息和用户输入) -> 
        提示模板 -> 聊天模型 -> 输出回答
        """
        def combine_retriever_and_input(user_input: dict) -> dict:
            """
            检索用户输入相关的文档，并将检索结果与用户输入组合成一个字典，作为提示模板的输入
            Args:
                user_input (str): 用户的输入文本（附带自动添加的历史记录）
            Returns:
                dict: 包含检索结果和用户输入的字典，格式为 {"retriever": retriever_str, "input": user_input}
            """
            retriever = self.vector_service.get_retriever()
            documents = retriever.invoke(user_input["input"])

            # 将检索到的文档列表转换为字符串形式
            retriever_str = ""
            if not documents:
                retriever_str = "没有检索到相关信息。"
            for doc in documents:
                retriever_str += f"文档内容：{doc.page_content}\n文档元数据：{doc.metadata}\n\n"

            prompt_input = {
                "retriever": retriever_str,
                # user_input是一个字典，包含用户输入和历史记录，我们需要将它们拆分开来传递给提示模板
                "input": user_input["input"],
                "history": user_input["history"]
            }
            return prompt_input

        chain = (
            RunnableLambda(combine_retriever_and_input)  # 要用 RunnableLambda 将普通函数转换为可运行的链式组件
            | self.prompt_template 
            | self.chat_model 
            | StrOutputParser()
        )

        # 增强链式组件，使其具有消息历史功能，能够在每次执行时获取当前会话的消息历史，并将其作为上下文信息传递给链中的组件
        enhanced_chain = RunnableWithMessageHistory(
            chain,
            get_message_history,
            input_messages_key="input",
            history_messages_key="history",
        )

        return enhanced_chain

if __name__ == "__main__":
    # session_id 配置
    session_config = {
        "configurable": {
            "session_id": "user_001"
        },
    }
    rag_service = RagService()
    user_input = {"input": "请介绍一下电影《魔鬼潜舰》的相关信息。"}
    result = rag_service.chain.stream(user_input, session_config)
    for chunk in result:
        print(chunk, end="", flush=True)