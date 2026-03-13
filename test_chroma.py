import chromadb
from chromadb.config import Settings
import os

# 测试 Chroma 持久化
print("测试 Chroma 持久化...")

# 清理旧的数据库（如果存在）
if os.path.exists("./chroma_db"):
    import shutil
    shutil.rmtree("./chroma_db")
    print("已清理旧的 chroma_db 目录")

# 创建客户端
client = chromadb.Client(
    Settings(
        persist_directory="./chroma_db"
    )
)
print("客户端创建成功")

# 创建集合
collection = client.get_or_create_collection("test")
print("集合创建成功")

# 添加文档
docs = ["测试文档 1", "测试文档 2", "测试文档 3"]
collection.add(
    documents=docs,
    ids=["1", "2", "3"]
)
print("文档添加成功")

# 检查文档数量
count = collection.count()
print(f"文档数量: {count}")

# 检索测试
results = collection.query(
    query_texts=["测试"],
    n_results=2
)
print(f"检索结果: {results['documents'][0]}")

# 检查 chroma_db 目录
if os.path.exists("./chroma_db"):
    print("✅ chroma_db 目录创建成功")
    print("目录内容:")
    for root, dirs, files in os.walk("./chroma_db"):
        for file in files:
            print(os.path.join(root, file))
else:
    print("❌ chroma_db 目录未创建")
