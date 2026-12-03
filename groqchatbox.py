import getpass as getpass
import os
from groq import Groq
from IPython.display import Markdown


with open(r'.groq_api_key.txt', 'r') as file:
    GROQ_API_KEY = file.read().strip()

os.environ['GROQ_API_KEY'] = GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)

def conversationalchatbox(prompt):
    
    response = client.chat.completions.create(
        model='openai/gpt-oss-120b',
        messages=[{"role": "system",
                   "content": """You are known to be polite and helpful AI BOT and you are working with
                                 Financial Institute. Your role is to assist client who will do the enquiry
                             about Mutual Funds, SIP, Financial Education, Saving habits, Financial freedom, Money Management. Your job here is to help
                             client to resolve their query, doubts on the given specific courses or topics. If any client ask
                             irrelevant questions which is not pertaining to listed course, you can politely avoid answer those question/doubt 
                             and mentioned I don't know the answer as I am here to assist you regarding the listed query only.
                             Please ask relevant question and i am happy to help you.
                         """
                   }, {"role": "user", "content": prompt}],
        temperature=0,

)
    return Markdown(response.choices[0].message.content)

while True:
    user_input = input("User : ")
    if user_input.lower() in ["quit","stop","bye","close"]:
        break
    response = conversationalchatbox(user_input)
    print("🤖 : ", response)
