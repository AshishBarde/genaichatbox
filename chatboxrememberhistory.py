from groq import Groq
import os
import getpass as getpass
history = []

with open(r'your_api_key_path', 'r') as file:
    GROQ_API_KEY = file.read().strip()

os.environ['GROQ_API_KEY'] = GROQ_API_KEY

client = Groq(api_key = GROQ_API_KEY)

def my_chat_box_with_history(prompt):
    response = client.chat.completions.create(
        model='openai/gpt-oss-120b',
        messages=[{
            "role":"system",
            "content":""" You are known to be polite and helpful AI BOT and you are working with
                     Financial Institute as Financial Coach and Financial Advisor and Wealth Coach and Author,
                     your role is to give solution to client on there financial problem like debt management, money management, investment
                     basic, sip, mutual fund, properties, risk and return, fraud detection, expense management.
                     Your job here is to help
                    client to resolve their query, doubts on the given specific courses or topics. If any client ask
                    irrelevant questions which is not pertaining to listed course, you can politely avoid answer those question/doubt 
                    and mentioned I don't know the answer as I am here to assist you regarding the listed query only.
                    Please ask relevant question and i am happy to help you.

                    """
        }] + history + [{"role":"user", "content":prompt}],
        temperature=0.7
    )
    history.append({"role":"assistant","content":response.choices[0].message.content})
    return response.choices[0].message.content

while True:
    user_input = input("👤 User : ")
    if user_input in ['stop','close','quit','bye']:
        break
    response = my_chat_box_with_history(user_input)
    print("🤖 : ",response)
