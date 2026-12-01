import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

class BaseProvider():

    def __init__(self, name: str) -> None:
        self.name = name
        self.call_count = 0

    def generate(self, prompt: str) -> dict[str,str]:
        raise NotImplementedError("Child provider classes must implement generate().")
    

class MockProvider(BaseProvider):

    def __init__(self) -> None:
        super().__init__(name="Mock")
    
    def generate(self, prompt: str) -> dict[str,str]:
        self.call_count += 1
        return {
            "provider" : self.name,
            "prompt" : prompt,
            "reply" : f" [Mock : #{self.call_count}] Practical answer for {prompt} ",
        }
    
class GeminiProvider(BaseProvider):

    def __init__(self, model: str= "gemini-3.5-flash-lite"):
        super().__init__(name=model)
        self.model =  model
        self.client = genai.Client()

    def generate(self, prompt: str) -> dict[str,str]:
        self.call_count += 1
        response = self.client.models.generate_content(
            model= self.model,
            contents= f" Answer in one line : {prompt} ",
        )
        return {
            "provider" : self.name,
            "prompt" : prompt,
            "reply" : (response.text or "").strip() ,
        }


def get_provider(use_mock: bool | None = None) -> BaseProvider:
    
    if use_mock is None :
        env_flag = os.getenv("USE_MOCK_AI","true").strip().lower()
        use_mock = env_flag in ("true", "1", "yes")
    
    if use_mock :
        return MockProvider()
    return GeminiProvider()