import os
from typing import Optional

class Config:
    OPENAI_API_KEY: str = "your-api-key"
    GEMINI_API_KEY: str = "your-api-key"
    MOONSHOT_API_KEY: str = "syour-api-key"
    ZHIPUAI_API_KEY: str = "8f05f2684f9e4de0a783a0dc26a630ad.FzDMD0u6o6kQx2Uo"
    TAVILY_API_KEY: str = "your-api-key"
    USE_MOCK: bool = False
    LLM_PROVIDER: str = "zhipuai"
    DEFAULT_MODEL: str = "gpt-4o-mini"
    GEMINI_MODEL: str = "gemini-3-flash-preview"
    MOONSHOT_MODEL: str = "moonshot-v1-8k"
    ZHIPUAI_MODEL: str = "glm-4.6v"
    MAX_ITERATIONS: int = 3
    MAX_SEARCH_RESULTS: int = 5

    @classmethod
    def get_openai_api_key(cls) -> str:
        return os.getenv("OPENAI_API_KEY", cls.OPENAI_API_KEY)

    @classmethod
    def get_gemini_api_key(cls) -> str:
        return os.getenv("GEMINI_API_KEY", cls.GEMINI_API_KEY)

    @classmethod
    def get_gemini_model(cls) -> str:
        return os.getenv("GEMINI_MODEL", cls.GEMINI_MODEL)

    @classmethod
    def get_moonshot_api_key(cls) -> str:
        return os.getenv("MOONSHOT_API_KEY", cls.MOONSHOT_API_KEY)

    @classmethod
    def get_moonshot_model(cls) -> str:
        return os.getenv("MOONSHOT_MODEL", cls.MOONSHOT_MODEL)

    @classmethod
    def get_zhipuai_api_key(cls) -> str:
        return os.getenv("ZHIPUAI_API_KEY", cls.ZHIPUAI_API_KEY)

    @classmethod
    def get_zhipuai_model(cls) -> str:
        return os.getenv("ZHIPUAI_MODEL", cls.ZHIPUAI_MODEL)

    @classmethod
    def get_tavily_api_key(cls) -> str:
        return os.getenv("TAVILY_API_KEY", cls.TAVILY_API_KEY)

    @classmethod
    def get_use_mock(cls) -> bool:
        return os.getenv("USE_MOCK", str(cls.USE_MOCK)).lower() == "true"

    @classmethod
    def get_llm_provider(cls) -> str:
        return os.getenv("LLM_PROVIDER", cls.LLM_PROVIDER).lower()


config = Config()
