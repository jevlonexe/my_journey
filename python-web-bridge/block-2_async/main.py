import asyncio
import time
from exceptions import ProviderError, ProviderTimeoutError, RateLimitError
from models import build_reply_length_map, filter_valid_prompts
from provider import get_provider, BaseProvider


async def safe_generate(provider: BaseProvider, prompt: str) -> dict[str, str]:
    t0 = time.perf_counter()
    try:
        result = await provider.generate(prompt)
    except RateLimitError as exc:
        print(f"[WARN] Rate limited ({exc.provider_name}): {exc}")
        return {"provider": exc.provider_name, "prompt": prompt, "reply": "ERROR 429"}
    except ProviderTimeoutError as exc:
        print(f"[WARN] Timeout ({exc.provider_name}): {exc}")
        return {"provider": exc.provider_name, "prompt": prompt, "reply": "ERROR TIMEOUT"}
    except ProviderError as exc:
        print(f"[WARN] Provider failure: {exc}")
        return {"provider": exc.provider_name, "prompt": prompt, "reply": "ERROR PROVIDER"}
    else:
        print(f"[OK] {result['provider']} answered '{prompt[:28]}...'")
        return result
    finally:
        elapsed_ms = (time.perf_counter() - t0) * 1000
        print(f"    -> task finished in {elapsed_ms:.1f} ms")


async def run_concurrent_batch() -> None:
    raw: list[dict] = [
        {"id": 1, "request": {"prompt": "Explain async/await in one line"}},
        {"id": 2, "request": {}},  # Invalid payload to test filter_valid_prompts
        {"id": 3, "request": {"prompt": "Why does blocking I/O slow down FastAPI?"}},
        {"id": 4, "request": {"prompt": "What does asyncio.gather() do?"}},
    ]

    prompts = filter_valid_prompts(raw)
    provider = get_provider()

    batch_start = time.perf_counter()
    tasks = [safe_generate(provider, prompt) for prompt in prompts]
    results = await asyncio.gather(*tasks)
    total_elapsed = time.perf_counter() - batch_start

    for row in results:
        print(f"[{row['provider']}] {row['reply']}")

    print(f"\nAll {len(results)} tasks completed concurrently in {total_elapsed:.2f}s")
    print("Reply Length Map:", build_reply_length_map(results))
    print(f"Total calls tracked on provider object: {provider.call_count}")


if __name__ == "__main__":
    asyncio.run(run_concurrent_batch())