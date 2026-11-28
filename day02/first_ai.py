import os
from dotenv import load_dotenv
from google import genai

#extracting info from .env file for use, gemini api token specifically
load_dotenv()

#creating a connection object. google automatically searches for apikey when obj is created.
client = genai.Client()

#send a prompt to gemini through google connection object over https to google's servers.
#the prompt and expected model is requested into a response obj.
print("Sending prompt to gemini ...........")
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explain what is API Key in 3 bullet points."
)

'''response also contains metadata like-
 token countings, satefy ratings, finish reaons,
so for clean response response.text is used.'''

print("\n.....Gemini Response..... ")
print(response.text)