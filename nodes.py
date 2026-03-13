from llm import call_gemini, call_llm
from search_tool import web_search, format_search_results
from rag import retrieve
from typing import List, Tuple


def generate_outline(query: str) -> List[str]:
    prompt = f"""你是一个研究报告撰写专家。请为以下研究问题设计一个清晰的报告结构。

研究问题：{query}

要求：
1. 输出5个段落标题，每个标题一行
2. 标题应该覆盖问题的不同方面
3. 标题要简洁明了

请直接输出标题，不要编号和其他说明："""
    result = call_llm(prompt)
    lines = [line.strip() for line in result.strip().split("\n") if line.strip()]
    outline = []
    for line in lines:
        for marker in ["1.", "2.", "3.", "4.", "5.", "1、", "2、", "3、", "4、", "5、", "一、", "二、", "三、", "四、", "五、"]:
            if line.startswith(marker):
                line = line[len(marker):].strip()
                break
        if line:
            outline.append(line)
    return outline[:5]


def search_node(topic: str) -> Tuple[List[str], str]:
    """
    搜索节点，整合 RAG 检索和 Web 搜索
    
    Args:
        topic: 搜索主题
    
    Returns:
        (rag_docs, combined_results): 知识库文档列表和合并后的结果
    """
    # 从知识库检索
    rag_docs = retrieve(topic)
    
    # Web 搜索
    web_results = web_search(topic)
    web_docs = format_search_results(web_results)
    
    # 合并结果
    combined_results = f"""知识库资料:
{"\n".join(rag_docs)}

互联网资料:
{web_docs}"""
    
    return rag_docs, combined_results


def reflection_node(context: str, topic: str) -> dict:
    prompt = f"""你是一个研究分析师。请评估当前收集的信息是否足够回答研究问题。

研究主题：{topic}

当前收集的资料：
{context}

请回答以下问题：
1. 信息是否足够充分？（回答"足够"或"不足"）
2. 如果不足，请提供2-3个新的搜索关键词，用逗号分隔

请按以下格式回答：
状态：足够/不足
关键词：xxx,xxx,xxx（如果足够则留空）"""
    result = call_llm(prompt)
    is_sufficient = "足够" in result
    keywords = []
    if not is_sufficient:
        if "关键词：" in result:
            keyword_line = result.split("关键词：")[-1].strip()
            keywords = [k.strip() for k in keyword_line.split(",") if k.strip()]
    return {
        "is_sufficient": is_sufficient,
        "keywords": keywords,
        "raw_response": result
    }


def summary_node(context: str, topic: str) -> str:
    prompt = f"""你是一个专业的研究报告撰写者。请根据以下资料撰写一个分析段落。

段落主题：{topic}

参考资料：
{context}

要求：
1. 撰写一个200-300字的分析段落
2. 观点要客观，基于资料进行分析
3. 语言流畅，逻辑清晰
4. 优先使用知识库中的信息

请直接输出段落内容："""
    return call_llm(prompt)


def final_report_node(query: str, sections: List[str]) -> str:
    combined = "\n\n".join([f"## {i+1}. {s[:50]}...\n\n{content}"
                            for i, (s, content) in enumerate(zip(sections, sections))])
    prompt = f"""请为以下研究报告撰写一个简短的总结。

研究问题：{query}

报告内容：
{combined[:2000]}

请输出一个100字左右的总结："""
    return call_llm(prompt)
