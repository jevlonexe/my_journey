from models import build_reply_length_map, filter_valid_prompts
from provider import get_provider

def main() -> None :

    raw: list[dict] = [
        {"id": 1, "request": {"prompt": "What does .get() do in a Python dict?"}},
        {"id": 2, "request": {}},
        {"id": 3, "request": {"prompt": "Why split Python code into multiple files?"}},
        {"id": 4, "meta": "missing request block entirely"},
        {"id": 5, "request": {"prompt": "What is self inside a Python class?"}},
    ]

    valid_prompts = filter_valid_prompts(raw)
    print(f"Filtered {len(valid_prompts)} valid prompts out of {len(raw)} payloads.\n")

    provider = get_provider()
    results = [ provider.generate(prompt) for prompt in valid_prompts ]

    for row in results:
        print(f"[{row['provider']}] {row['reply']}")

    print("\nReply Length Map:", build_reply_length_map(results))
    print(f"Total calls tracked on provider object: {provider.call_count}")

if __name__ == "__main__":
    main()