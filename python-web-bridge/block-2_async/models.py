def extract_prompt_safely(raw: dict) -> str | None:
    request = raw.get("request", {})
    if not isinstance(request, dict):
        return None
    prompt = request.get("prompt")
    if not isinstance(prompt, str):
        return None
    return prompt.strip()


def filter_valid_prompts(raw: list[dict]) -> list[str]:
    extracted = [extract_prompt_safely(item) for item in raw]
    return [text for text in extracted if text is not None]


def build_reply_length_map(results: list[dict[str, str]]) -> dict[str, int]:
    return {
        item.get("prompt", "unknown")[:24]: len(item.get("reply", ""))
        for item in results
    }