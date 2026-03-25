"""
离线流程：知识库
"""
import os
import hashlib
import time
import config_data as config
from langchain_chroma import Chroma
from langchain_community.embeddings.dashscope import DashScopeEmbeddings
from utils.tools import Tools
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader, CSVLoader
from langchain_core.documents import Document

def check_md5(md5_str: str):
    """
    检查传入的md5字符串是否已处理过
    Args:
        md5_str (str): 待判断的md5字符串
    Returns:
        bool: 
            - True: 已处理过
            - False: 未处理过
    """
    if not os.path.exists(config.md5_path):
        open(config.md5_path, 'w', encoding='utf-8').close()
        return False
    else :
        for line in open(config.md5_path, 'r', encoding='utf-8').readlines():
            line = line.strip()     # 除去前后空格回车
            if line == md5_str:
                return True
        return False

def save_md5(md5_str: str):
    """
    将传入的md5字符串保存至文件
    Args:
        md5_str (str): 待存入的md5字符串
    Returns:
        None
    """
    with open(config.md5_path, 'a', encoding='utf-8') as f:
        f.write(md5_str + '\n')

def get_string_md5(str_bytes: bytes, encoding='utf-8'):
    """
    将传入的字符串转换为md5字符串
    Args:
        input_str (str): 待转换的字符串
        encoding (str, optional): 字符串编码格式，默认为 'utf-8'
    Returns:
        str: 转换后的md5字符串
    """
    # 创建 md5 对象
    md5_obj = hashlib.md5()
    # 更新 md5 对象
    md5_obj.update(str_bytes)
    # 获取 md5 十六进制字符串
    md5_hex = md5_obj.hexdigest()

    return md5_hex

def save_file_from_upload(
        file: bytes,
        filename,
        save_dir='./data/',
    ):
    """
    保存前端上传的文件到指定目录，自动创建目录并防止同名覆盖。
    返回保存后文件的完整路径。
    Args:
        file (bytes): 文件内容的字节流
        filename (str): 文件名，包含扩展名
        save_dir (str, optional): 文件保存的目录路径，默认为 './data/'
    """
    # 自动创建目录
    os.makedirs(save_dir, exist_ok=True)
    # 时间戳
    save_path = os.path.join(save_dir, f"{int(time.time())}_{filename}")
    with open(save_path, 'wb') as out_file:
        out_file.write(file)
    return save_path

class KnowledgeBaseService(object):
    def __init__(self):
        """
        离线流程知识库服务类，包含知识的向量化与存储功能
        Attributes:
            chroma (Chroma): 向量存储的实例，Chroma数据库
            splitter: 文本分割器的对象，仅支持文本数据的分割，其他类型的数据不进行分割
        """
        # 向量存储的实例，Chroma数据库
        self.chroma = Chroma(
            # 向量存储名
            collection_name=config.db_name,
            # 指定向量数据库的嵌入模型
            embedding_function=DashScopeEmbeddings(
                model="text-embedding-v4",
                dashscope_api_key=Tools.load_api_key("DASHSCOPE_API_KEY")
            ),
            # 存储路径
            persist_directory=config.chroma_dir
        )
        # 文本分割器的对象
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=config.separators,
            length_function=len,
        )

    def upload_by_bytes(self, file: bytes, filename):
        """
        将传入的数据，进行向量化，存入向量数据库中
        Args:
            file (bytes): 待处理的文件，字节流格式
            filename (str): 文件名
        Returns:
            str: 处理结果的文本描述
        """
        
        # md5 校验
        md5_hex = get_string_md5(file)
        if check_md5(md5_hex):
            return f"[跳过] {filename} 已处理过"
        
        # 保存文件
        save_path = save_file_from_upload(file, filename)
        
        # 根据文件类型进行处理
        file_type = Tools.get_file_type(filename)
        if file_type == 'txt':
            # 初始化文本加载器
            text_loader = TextLoader(
                file_path=save_path,
                encoding='utf-8',
            )

            # 加载为 Document 对象（单个）
            pro_doc = text_loader.load()

            # 超过阈值才进行分割
            if len(file.decode('utf-8')) > config.max_split_char_number:
                knowledge_chunks: list[Document] = self.splitter.split_documents(pro_doc)
            else :
                knowledge_chunks = pro_doc
            
            # 向量化并存储
            self.chroma.add_documents(
                documents=knowledge_chunks,
                ids=["id" + str(i) for i in range(1, len(knowledge_chunks) + 1)]
            )

        elif file_type == 'csv':
            # 初始化CSV加载器
            csv_loader = CSVLoader(
                file_path=save_path,
                csv_args={
                    "delimiter": ",",
                },
                encoding='utf-8',
            )

            # 加载为 Document 对象列表
            knowledge_chunks: list[Document] = []
            for doc in csv_loader.lazy_load():
                knowledge_chunks.append(doc)

            # 向量化并存储
            self.chroma.add_documents(
                documents=knowledge_chunks,
                ids=["id" + str(i) for i in range(1, len(knowledge_chunks) + 1)]
            )
        
        else:
            return f"[跳过] {filename} 文件类型不受支持"
        
        # 记录 md5
        save_md5(md5_hex)

        return f"[成功] {filename} 已处理并存储至知识库"

if __name__ == "__main__":
    # test
    test_str = "这是一个测试字符串啊。"
    test_bytes = test_str.encode('utf-8')
    service = KnowledgeBaseService()
    result = service.upload_by_bytes(test_bytes, "test.txt")
    print(result)