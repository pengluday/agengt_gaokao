#!/usr/bin/env python3
"""
OpenAI API 测试脚本

使用方式:
1. 使用 config.py 中的配置: python test_openai.py
2. 命令行参数覆盖: python test_openai.py <your-api-key>
3. 环境变量覆盖: OPENAI_API_KEY='your-key' python test_openai.py
"""

import sys
from openai import OpenAI
from config import config

def get_api_key():
    """获取 API Key，优先级: 命令行参数 > 环境变量 > config.py"""
    if len(sys.argv) > 1:
        return sys.argv[1]
    
    return config.get_openai_api_key()

def test_openai_api(api_key):
    """测试 OpenAI API 连接"""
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
        print(f"✅ API 连接成功!")
        print(f"📝 响应: {result}")
        print(f"📊 模型: {response.model}")
        print(f"🎯 用量: {response.usage.prompt_tokens} prompt tokens, {response.usage.completion_tokens} completion tokens")
        return True
        
    except Exception as e:
        print(f"❌ API 连接失败: {e}")
        return False

if __name__ == "__main__":
    api_key = get_api_key()
    
    if not api_key:
        print("❌ 未提供 API Key")
        print("使用方式:")
        print("  python test_openai.py (使用 config.py 中的配置)")
        print("  python test_openai.py <your-api-key>")
        print("  OPENAI_API_KEY='your-key' python test_openai.py")
        sys.exit(1)
    
    success = test_openai_api(api_key)
    sys.exit(0 if success else 1)
