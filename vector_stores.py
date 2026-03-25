"""
在线流程：知识库
"""
from langchain_chroma import Chroma
import config_data as config

class VectorStoreService(object):
    def __init__(self, embedding_model):
        """
        在线流程知识库服务类，包含对用户输入文本的向量化与检索返回功能
        Args:
            embedding_model (DashScopeEmbeddings): 嵌入模型的实例，提供文本向量化功能
            vector_store (Chroma): 向量存储的实例，Chroma数据库
        """
        self.embedding_model = embedding_model
        self.vector_store = Chroma(
            collection_name=config.db_name,
            embedding_function=self.embedding_model,
            persist_directory=config.chroma_dir,
        )
    
    def get_retriever(self):
        """
        返回向量存储的检索器对象
        """
        return self.vector_store.as_retriever(search_kawargs={"k": config.top_k})
    
if __name__ == "__main__":
    from langchain_community.embeddings.dashscope import DashScopeEmbeddings
    from utils.tools import Tools
    embedding_model = DashScopeEmbeddings(
        model=config.embedding_model_name,
        dashscope_api_key=Tools.load_api_key("DASHSCOPE_API_KEY")
    )
    retriever = VectorStoreService(embedding_model).get_retriever()

    result = retriever.invoke("魔鬼潜舰")
    for item in result:
        print(item.page_content)