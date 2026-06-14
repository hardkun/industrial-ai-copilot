import json

from crud.chunks import list_chunks
from services.chat_service import generate_answer
from services.embedding_service import get_embedding
from utils.similarity import cosine_similarity


TECH_NOTICE = "以下建议仅供技术参考，最终处理应由工程人员确认。"


def retrieve_chunks(question: str, top_k: int):
    rows = list_chunks()
    if not rows:
        return []

    query_embedding = get_embedding(question)
    scored_chunks = []

    for row in rows:
        embedding = json.loads(row["embedding"])
        score = cosine_similarity(query_embedding, embedding)
        scored_chunks.append(
            {
                "source": row["source"],
                "category": row["category"],
                "text": row["text"],
                "score": score,
            }
        )

    scored_chunks.sort(key=lambda chunk: chunk["score"], reverse=True)
    return scored_chunks[:top_k]


def generate_rag_answer(question: str, chunks: list[dict]):
    references = []
    for index, chunk in enumerate(chunks, start=1):
        references.append(
            f"[资料{index}]\n"
            f"来源：{chunk['source'] or '未知'}\n"
            f"分类：{chunk['category'] or '未分类'}\n"
            f"内容：{chunk['text']}"
        )

    reference_text = "\n\n".join(references)
    messages = [
        {
            "role": "system",
            "content": (
                "你是工业技术资料智能助手。"
                "请只基于用户提供的参考资料回答问题。"
                "如果参考资料不足以回答，请明确说明资料不足，不要编造。"
                f"回答中必须包含提示：{TECH_NOTICE}"
            ),
        },
        {
            "role": "user",
            "content": (
                f"问题：{question}\n\n"
                f"参考资料：\n{reference_text}\n\n"
                "请基于以上资料给出简洁、清晰的中文回答。"
            ),
        },
    ]

    return generate_answer(messages)
