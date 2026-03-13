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


def ingest_documents(docs):
    """
    将文档添加到知识库中
    
    Args:
        docs: 文档列表
    """
    # 生成文档的嵌入向量
    embeddings = model.encode(docs).tolist()
    
    # 将文档和嵌入向量添加到向量数据库
    for i, doc in enumerate(docs):
        collection.add(
            documents=[doc],
            embeddings=[embeddings[i]],
            ids=[str(i)]
        )


# 示例用法
if __name__ == "__main__":
    # 示例文档
    docs = [
        "OpenClaw 是一个开源机器人项目",
        "OpenClaw 最近在 GitHub 上非常火",
        "它使用模块化机械结构",
        "OpenClaw 支持多种编程语言",
        "该项目由一群机器人爱好者开发",
        "OpenClaw 可以用于教育和研究目的"
    ]
    
    # 入库
    # ingest_documents(docs)
    # print("文档入库完成！")
    print("文档数量:", collection.count())

    docs = collection.get()
    print("文档内容:", docs["documents"])

    results = collection.query(
        query_texts=["openclaw"],
        n_results=2
    )

    print("检索结果:", results["documents"])
    # python ingest.py
    from rag import retrieve
    results = retrieve("OpenClaw")
    print(results)
