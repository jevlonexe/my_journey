from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

load_dotenv()
client = genai.Client()

#The chat remeber every user input and AI reply.
chat = client.chats.create(
    model = "gemini-3.5-flash-lite",
    config = types.GenerateContentConfig(
        system_instruction = "You are a helpful coding mentor. Keep answers brief and practical.",
    )
)

print("AI Coding Mentor Ready! Type 'quit' or 'exit' to stop.\n")

#try except help handling errors and line22-23 for saving token when user sends blank
while True:
    user_input = input("\nYou :").strip()
    if not user_input:
        continue
    if user_input.lower() in ('quit','exit'):
         print("Session ended. Goodbye!")
         break 
    try:
        response = chat.send_message(user_input)
        print("\n AI: ", response.text)
    except APIError as e:
        print(f"\n[API Error] Google returned an error: {e.message}\n")
    except Exception as e:
        print(f"\n[Unexpected Error] Something went wrong: {e}\n")