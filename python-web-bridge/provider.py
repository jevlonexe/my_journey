import os
import asyncio
from dotenv import load_dotenv
from google import genai
from exceptions import ProviderError, ProviderTimeoutError, RateLimitError

load_dotenv()


class BaseProvider:

    def __init__(self, name: str) -> None:
        self.name = name
        self.call_count = 0

    async def generate(self, prompt: str, timeout_s: float = 15.0) -> dict[str, str]:
        raise NotImplementedError("Child provider classes must implement generate().")


class MockProvider(BaseProvider):

    def __init__(self, delay_s: float = 0.5) -> None:
        super().__init__(name="Mock")
        self.delay_s = delay_s

    async def generate(self, prompt: str, timeout_s: float = 15.0) -> dict[str, str]:
        self.call_count += 1
        await asyncio.sleep(self.delay_s)
        if "TRIGGER_429" in prompt.upper():
            raise RateLimitError(self.name, "Simulated Gemini 429 quota spike.")
        if "TRIGGER_TIMEOUT" in prompt.upper():
            raise ProviderTimeoutError(self.name, timeout_s)
        return {
            "provider": self.name,
            "prompt": prompt,
            "reply": f"[ASYNC Mock #{self.call_count}] Answer for {prompt}",
        }


class GeminiProvider(BaseProvider):

    def __init__(self, model: str = "gemini-3.5-flash-lite") -> None:
        super().__init__(name=model)
        self.model = model
        self.client = genai.Client()

    async def generate(self, prompt: str, timeout_s: float = 15.0) -> dict[str, str]:
        self.call_count += 1
        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=f"Answer in one line: {prompt}",
            )
        except Exception as exp:
            if "429" in str(exp) or "rate" in str(exp).lower():
                raise RateLimitError(provider_name=self.name) from exp
            raise ProviderError(
                message=str(exp),
                provider_name=self.name,
                retryable=False,
            ) from exp
        return {
            "provider": self.name,
            "prompt": prompt,
            "reply": (response.text or "").strip(),
        }


async def generate_with_retry(
    provider: BaseProvider,
    prompt: str,
    timeout_s: float = 10.0,
    maxretry: int = 2,
) -> dict[str, str]:
    for attempt in range(maxretry + 1):
        try:
            return await asyncio.wait_for(
                provider.generate(prompt, timeout_s=timeout_s),
                timeout=timeout_s,
            )
        except asyncio.TimeoutError:
            err: ProviderError = ProviderTimeoutError(provider.name, timeout_s)
        except ProviderError as exc:
            err = exc

        if not err.retryable or attempt == maxretry:
            raise err

        await asyncio.sleep(0.5 * (attempt + 1))
    raise ProviderError("Unreachable retry state.", provider_name=provider.name)


def get_provider(use_mock: bool | None = None) -> BaseProvider:
    if use_mock is None:
        env_flag = os.getenv("USE_MOCK_AI", "true").strip().lower()
        use_mock = env_flag in ("true", "1", "yes")

    if use_mock:
        return MockProvider()
    return GeminiProvider()