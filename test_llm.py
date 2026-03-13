#!/usr/bin/env python3
"""
LLM API 测试脚本

使用方式:
1. 使用 config.py 中的配置: python test_llm.py
2. 指定 LLM Provider: python test_llm.py openai/gemini
    python test_llm.py gemini
3. 环境变量覆盖: LLM_PROVIDER=gemini python test_llm.py
"""

import sys
from openai import OpenAI
from google import genai
from config import config

def get_provider():
    """获取 LLM Provider，优先级: 命令行参数 > 环境变量 > config.py"""
    if len(sys.argv) > 1:
        return sys.argv[1].lower()
    return config.get_llm_provider()

def test_openai():
    """测试 OpenAI API 连接"""
    api_key = config.get_openai_api_key()
    print(f"🔑 Provider: OpenAI")
    print(f"🔑 API Key: {api_key[:10]}...{api_key[-4:]}")
    print("🧪 测试 OpenAI API 连接...\n")

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "请回复'测试成功'"}],
            max_tokens=10
        )
        result = response.choices[0].message.content
        print(f"✅ OpenAI API 连接成功!")
        print(f"📝 响应: {result}")
        print(f"📊 模型: {response.model}")
        print(f"🎯 用量: {response.usage.prompt_tokens} prompt tokens, {response.usage.completion_tokens} completion tokens")
        return True
    except Exception as e:
        print(f"❌ OpenAI API 连接失败: {e}")
        return False

def test_gemini():
    """测试 Gemini API 连接"""
    api_key = config.get_gemini_api_key()
    print(f"🔑 Provider: Gemini")
    print(f"🔑 API Key: {api_key[:10]}...{api_key[-4:]}")
    print("🧪 测试 Gemini API 连接...\n")

    try:
        # 使用新的 genai 库
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=config.get_gemini_model(),
            contents="今天杭州温度多少"
        )
        result = response.text
        print(f"✅ Gemini API 连接成功!")
        print(f"📝 响应: {result}")
        print(f"📊 模型: {config.get_gemini_model()}")
        return True
    except Exception as e:
        print(f"❌ Gemini API 连接失败: {e}")
        return False

def test_zhipuai():
    """测试 智谱AI API 连接"""
    api_key = config.get_zhipuai_api_key()
    print(f"🔑 Provider: 智谱AI")
    print(f"🔑 API Key: {api_key[:10]}...{api_key[-4:]}")
    print("🧪 测试 智谱AI API 连接...\n")

    try:
        from zai import ZhipuAiClient
        client = ZhipuAiClient(api_key=api_key)
        response = client.chat.completions.create(
            model=config.get_zhipuai_model(),
            messages=[{"role": "user", "content": "请回复'测试成功'"}],
            max_tokens=10
        )
        result = response.choices[0].message
        print(f"✅ 智谱AI API 连接成功!")
        print(f"📝 响应: {result}")
        return True
    except Exception as e:
        print(f"❌ 智谱AI API 连接失败: {e}")
        return False

if __name__ == "__main__":
    provider = get_provider()
    
    if provider not in ["openai", "gemini", "moonshot", "zhipuai"]:
        print("❌ 不支持的 Provider")
        print("使用方式:")
        print("  python test_llm.py (使用 config.py 中的配置)")
        print("  python test_llm.py openai")
        print("  python test_llm.py gemini")
        print("  python test_llm.py moonshot")
        print("  python test_llm.py zhipuai")
        print("  LLM_PROVIDER=gemini python test_llm.py")
        sys.exit(1)
    
    if provider == "openai":
        success = test_openai()
    elif provider == "gemini":
        success = test_gemini()
    elif provider == "moonshot":
        success = test_moonshot()
    else:  # zhipuai
        success = test_zhipuai()
    sys.exit(0 if success else 1)
