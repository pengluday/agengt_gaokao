import chromadb
from sentence_transformers import SentenceTransformer
import os

# 获取当前目录的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
persist_dir = os.path.join(current_dir, "chroma_db")

# 初始化嵌入模型和向量数据库
model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path=persist_dir)
collection = client.get_or_create_collection("knowledge")


def retrieve(query, k=3):
    """
    从知识库中检索相关文档
    
    Args:
        query: 查询语句
        k: 返回的文档数量
    
    Returns:
        相关文档列表
    """
    # 生成查询的嵌入向量
    embedding = model.encode([query]).tolist()[0]
    
    # 在向量数据库中查询
    results = collection.query(
        query_embeddings=[embedding],
        n_results=k
    )
    
    # 返回文档列表
    return results["documents"][0]
