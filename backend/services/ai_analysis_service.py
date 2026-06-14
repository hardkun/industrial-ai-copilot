import json


RISK_NOTICE = (
    "\u4ee5\u4e0b\u5206\u6790\u4ec5\u4f9b\u6280\u672f\u53c2\u8003"
    "\uff0c\u6700\u7ec8\u5904\u7406\u5e94\u7531\u5de5\u7a0b\u4eba"
    "\u5458\u7ed3\u5408\u56fe\u7eb8\u3001\u6807\u51c6\u548c\u73b0"
    "\u573a\u60c5\u51b5\u786e\u8ba4\u3002"
)


def analyze_issue(issue: dict) -> dict:
    from services.chat_service import generate_answer

    messages = [
        {
            "role": "system",
            "content": (
                "You are an industrial technical assistant. "
                "Analyze the issue based only on its title, description, and category. "
                "Return JSON only, with these string fields: "
                "ai_summary, ai_possible_causes, ai_suggestions, risk_notice. "
                f"The risk_notice field must include this sentence: {RISK_NOTICE}"
            ),
        },
        {
            "role": "user",
            "content": (
                f"Title: {issue['title']}\n"
                f"Description: {issue['description']}\n"
                f"Category: {issue['category'] or 'uncategorized'}"
            ),
        },
    ]

    raw_answer = generate_answer(messages)
    return parse_analysis(raw_answer)


def parse_analysis(raw_answer: str) -> dict:
    text = raw_answer.strip()
    if text.startswith("```json"):
        text = text.removeprefix("```json").removesuffix("```").strip()
    elif text.startswith("```"):
        text = text.removeprefix("```").removesuffix("```").strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = {
            "ai_summary": text,
            "ai_possible_causes": "\u672a\u80fd\u4ece\u6a21\u578b\u56de\u7b54\u4e2d\u89e3\u6790\u51fa\u7ed3\u6784\u5316\u53ef\u80fd\u539f\u56e0\u3002",
            "ai_suggestions": "\u8bf7\u7ed3\u5408\u95ee\u9898\u6458\u8981\u8fdb\u4e00\u6b65\u6392\u67e5\u3002",
            "risk_notice": RISK_NOTICE,
        }

    analysis = {
        "ai_summary": clean_analysis_field(data.get("ai_summary", "")),
        "ai_possible_causes": clean_analysis_field(data.get("ai_possible_causes", "")),
        "ai_suggestions": clean_analysis_field(data.get("ai_suggestions", "")),
        "risk_notice": clean_analysis_field(data.get("risk_notice", "")),
    }

    if not analysis["risk_notice"]:
        analysis["risk_notice"] = RISK_NOTICE

    if RISK_NOTICE not in analysis["risk_notice"]:
        analysis["risk_notice"] = f"{analysis['risk_notice']}\n{RISK_NOTICE}"

    return analysis


def clean_analysis_field(value) -> str:
    if value is None:
        return ""

    if isinstance(value, str):
        return value.strip()

    if isinstance(value, list):
        return "\n".join(str(item).strip() for item in value if str(item).strip())

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)

    return str(value).strip()
