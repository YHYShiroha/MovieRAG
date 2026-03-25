# md5
md5_path = "./md5.text"

# chromadb
chroma_dir = "./vdb"
db_name = "rag_db1"

# text-splitter
chunk_size = 1000
chunk_overlap = 200
separators = ["\n\n", "\n", " ", ""]
max_split_char_number = 1000   # 文本分隔阈值，当文本长度超过该值时，才进行分割，否则不进行分割

# rag-topk
top_k = 3

# ALiYun model-id
embedding_model_name = "text-embedding-v4"
chat_model_name = "qwen3-max"

# session_id
session_config = {
    "configurable": {
        "session_id": "user_001"
    },
}