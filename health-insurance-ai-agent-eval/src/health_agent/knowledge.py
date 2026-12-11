from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import DATA_DIR


@dataclass
class KnowledgeDocument:
    title: str
    content: str
    source: str

    def search(self, query: str, max_chars: int = 500) -> list[str]:
        """Very small local keyword retrieval for prototype use.

        Production should replace this with chunking, embeddings, hybrid search,
        reranking, source versioning and permission control.
        """
        keywords = [token for token in query.replace("，", " ").replace("。", " ").split() if len(token) >= 2]
        if not keywords:
            return [self.content[:max_chars]]

        sentences = [s.strip() for s in self.content.replace("\n", "。").split("。") if s.strip()]
        scored: list[tuple[int, str]] = []
        for sentence in sentences:
            score = sum(keyword in sentence for keyword in keywords)
            if score > 0:
                scored.append((score, sentence))
        scored.sort(reverse=True, key=lambda item: item[0])
        return [sentence for _, sentence in scored[:3]] or [self.content[:max_chars]]


def load_sample_policy() -> KnowledgeDocument:
    path = DATA_DIR / "sample_policy" / "sample_health_insurance_policy.txt"
    content = path.read_text(encoding="utf-8") if path.exists() else "示例保单文件缺失。"
    return KnowledgeDocument(
        title="示例健康保险保单文本（虚构）",
        content=content,
        source=str(path),
    )


def load_policy_text(policy_text: str | None = None) -> KnowledgeDocument:
    if policy_text and policy_text.strip():
        return KnowledgeDocument(
            title="用户提供的保单文本",
            content=policy_text,
            source="user_input",
        )
    return load_sample_policy()
