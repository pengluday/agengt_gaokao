from dataclasses import dataclass, field
from typing import List, Any


@dataclass
class ResearchState:
    query: str
    outline: List[str] = field(default_factory=list)
    sections: List[str] = field(default_factory=list)
    search_history: List[Any] = field(default_factory=list)
    current_section: str = ""
    current_context: List[Any] = field(default_factory=list)
    iteration_count: int = 0
    max_iterations: int = 3

    def add_search_result(self, result: Any):
        self.search_history.append(result)
        self.current_context.append(result)

    def clear_context(self):
        self.current_context = []

    def add_section(self, content: str):
        self.sections.append(content)
