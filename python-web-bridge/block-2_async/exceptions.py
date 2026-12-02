class ProviderError(Exception):
    def __init__(self, message: str, provider_name: str, retryable: bool = False) -> None:
        super().__init__(message)
        self.provider_name = provider_name
        self.retryable = retryable

class RateLimitError(ProviderError):
    def __init__(self, provider_name: str, message: str = "Rate limit exceeded(429).") -> None:
        super().__init__( message = message, provider_name = provider_name, retryable = True)

class ProviderTimeoutError(ProviderError):
    def __init__(self, provider_name: str, timeout_s: float) -> None:
        super().__init__(
            message= f"Provider '{provider_name}' timed out after {timeout_s}",
            provider_name = provider_name,
            retryable = True,
        )