from state import ResearchState
from nodes import generate_outline, search_node, reflection_node, summary_node
import os
from datetime import datetime
import re
# 

class ResearchAgent:
    def __init__(self, max_iterations: int = 3):
        self.max_iterations = max_iterations

    def research(self, query: str, output_dir: str = "output") -> str:
        state = ResearchState(query=query, max_iterations=self.max_iterations)

        print(f"\n{'='*60}")
        print(f"开始研究: {query}")
        print(f"{'='*60}\n")

        outline = generate_outline(query)
        state.outline = outline

        print(f"📋 报告结构:")
        for i, section in enumerate(outline, 1):
            print(f"   {i}. {section}")
        print()

        report_sections = []

        for i, section in enumerate(outline, 1):
            print(f"\n{'─'*40}")
            print(f"🔍 研究第 {i}/{len(outline)} 部分: {section}")
            print(f"{'─'*40}")

            state.current_section = section
            state.clear_context()
            context_parts = []

            for iteration in range(self.max_iterations):
                print(f"\n  📌 迭代 {iteration + 1}/{self.max_iterations}")

                search_query = section
                if iteration > 0 and state.current_context:
                    last_reflection = state.current_context[-1] if state.current_context else None
                    if last_reflection and hasattr(last_reflection, 'get'):
                        keywords = last_reflection.get('keywords', [])
                        if keywords:
                            search_query = f"{section} {' '.join(keywords[:2])}"

                print(f"  🔎 搜索: {search_query}")
                rag_docs, combined_results = search_node(search_query)
                context_parts.append(combined_results)
                state.add_search_result(combined_results)

                print(f"  🤔 反思中...")
                reflection = reflection_node("\n".join(context_parts), section)
                state.current_context.append(reflection)

                if reflection["is_sufficient"]:
                    print(f"  ✅ 信息已足够")
                    break
                else:
                    print(f"  ⚠️  信息不足，继续搜索...")
                    if reflection["keywords"]:
                        print(f"  💡 建议关键词: {', '.join(reflection['keywords'])}")

            print(f"\n  📝 撰写段落...")
            paragraph = summary_node("\n".join(context_parts), section)
            state.add_section(paragraph)
            report_sections.append((section, paragraph))
            print(f"  ✅ 段落完成 ({len(paragraph)} 字)")

        print(f"\n{'='*60}")
        print("📊 生成最终报告")
        print(f"{'='*60}\n")

        final_report = self._format_report(query, report_sections)
        output_file = self._save_markdown(query, final_report, output_dir)
        print(f"✅ 报告已保存到: {output_file}")
        return final_report

    def _format_report(self, query: str, sections: list) -> str:
        lines = [f"# 研究报告：{query}\n"]
        lines.append("=" * 60 + "\n")

        for i, (title, content) in enumerate(sections, 1):
            lines.append(f"\n## {i}. {title}\n")
            lines.append("-" * 40 + "\n")
            lines.append(f"{content}\n")

        lines.append("\n" + "=" * 60)
        lines.append("\n*报告由 Mini Research Agent 生成*\n")
        return "\n".join(lines)

    def _save_markdown(self, query: str, content: str, output_dir: str) -> str:
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_query = re.sub(r'[^\w\s-]', '', query).strip()
        safe_query = re.sub(r'[-\s]+', '_', safe_query)
        filename = f"{timestamp}_{safe_query[:50]}.md"
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath


def main():
    agent = ResearchAgent(max_iterations=3)
    agent.research("OpenClaw最近有什么重大发布？")


if __name__ == "__main__":
    main()
