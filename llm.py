from openai import OpenAI
from google import genai
from config import config

USE_MOCK = config.get_use_mock()
LLM_PROVIDER = config.get_llm_provider()

openai_client = None
gemini_client = None
moonshot_client = None
zhipuai_client = None

if not USE_MOCK:
    if LLM_PROVIDER == "openai":
        openai_client = OpenAI(api_key=config.get_openai_api_key())
    elif LLM_PROVIDER == "gemini":
        # 使用新的 genai 库
        gemini_client = genai.Client(api_key=config.get_gemini_api_key())
    elif LLM_PROVIDER == "moonshot":
        # 使用 Moonshot AI（国内免费 LLM）
        moonshot_client = OpenAI(
            api_key=config.get_moonshot_api_key(),
            base_url="https://api.moonshot.cn/v1"
        )
    elif LLM_PROVIDER == "zhipuai":
        # 使用 智谱AI（国内 LLM）
        from zai import ZhipuAiClient
        zhipuai_client = ZhipuAiClient(api_key=config.get_zhipuai_api_key())


def call_llm(prompt: str, model: str = "gpt-4o-mini") -> str:
    if USE_MOCK:
        return mock_llm_response(prompt)

    if LLM_PROVIDER == "gemini":
        return call_gemini(prompt)
    elif LLM_PROVIDER == "moonshot":
        # 使用 Moonshot AI
        response = moonshot_client.chat.completions.create(
            model=config.get_moonshot_model(),
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    elif LLM_PROVIDER == "zhipuai":
        # 使用 智谱AI
        response = zhipuai_client.chat.completions.create(
            model=config.get_zhipuai_model(),
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content

    response = openai_client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content


def call_llm_with_system(prompt: str, system_prompt: str, model: str = "gpt-4o-mini") -> str:
    if USE_MOCK:
        return mock_llm_response(prompt)

    if LLM_PROVIDER == "gemini":
        return call_gemini_with_system(prompt, system_prompt)
    elif LLM_PROVIDER == "moonshot":
        # 使用 Moonshot AI
        response = moonshot_client.chat.completions.create(
            model=config.get_moonshot_model(),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    elif LLM_PROVIDER == "zhipuai":
        # 使用 智谱AI
        response = zhipuai_client.chat.completions.create(
            model=config.get_zhipuai_model(),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content

    response = openai_client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content


def call_gemini(prompt: str) -> str:
    if USE_MOCK:
        return mock_llm_response(prompt)
    
    # 使用新的 API 格式
    response = gemini_client.models.generate_content(
        model=config.get_gemini_model(),
        contents=prompt
    )
    return response.text


def call_gemini_with_system(prompt: str, system_prompt: str) -> str:
    if USE_MOCK:
        return mock_llm_response(prompt)
    
    # 使用新的 API 格式
    full_prompt = f"{system_prompt}\n\n{prompt}"
    response = gemini_client.models.generate_content(
        model=config.get_gemini_model(),
        contents=full_prompt
    )
    return response.text


def mock_llm_response(prompt: str) -> str:
    if "报告结构" in prompt or "outline" in prompt.lower():
        return "OpenClaw是什么\n为什么爆火\n用户评价\n技术分析\n未来趋势"
    elif "信息是否足够" in prompt or "reflection" in prompt.lower():
        return "状态：足够\n关键词："
    elif "撰写一个分析段落" in prompt or "summary" in prompt.lower():
        return "OpenClaw是一个新兴的技术项目，近期获得了广泛关注。根据搜索结果显示，该项目在GitHub上获得了大量star，社区讨论热度很高。技术方面，它采用创新的设计理念，解决了传统方案的痛点。用户反馈积极，认为它具有很大的应用潜力。"
    else:
        return "这是一个模拟的LLM响应。在实际使用中，这里会调用真实的OpenAI API。"
