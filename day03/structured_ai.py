import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
client = genai.Client()

#We define the exact Json shape we need from AI as response
#BaseModel guides ai to get required kind of output datatype
class StudyTopic(BaseModel):
    topic_name: str
    difficulty_lvl: str
    est_hours: int
    key_concepts: list[str]
    one_line_summ: str

#Send prompt along with system instructions(ai persona and behaviour)
#Here mime_type and response_schema locks the output decorder matching studytopic format and in form of json
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Breakdown Python virtual environment for a beginner.",
    config= types.GenerateContentConfig(
        system_instruction=" You are a consise senior software engineer, mentoring a beginner. Avoid fluff.",
        response_mime_type="application/json",
        response_schema=StudyTopic,
        #Temperature help us control randomness.. 0.0 for factual till 1.0 for creative
        temperature=0.2,
    ),
)

#We parse the json string into python dict.
data= json.loads(response.text)

print("Raw JSON from Gemini: \n", response.text)
print("\nAccessing individual fields:")
print("Topic:", data["topic_name"])
print("Hours:", data["est_hours"])
print("Concepts:", ", ".join(data["key_concepts"]))