import langchain
print(langchain.__version__)

with open(r'.googleai_api_key.txt', 'r') as file:
    GOOGLE_API_KEY = file.read().strip()
with open(r'.groq_api_key.txt', 'r') as file1:
    GROQ_API_KEY = file1.read().strip()


from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# create different chat model
chat_model1 = ChatGoogleGenerativeAI(api_key=GOOGLE_API_KEY,
                                    model='gemini-3.6-flash')
chat_model2 = ChatGroq(api_key=GROQ_API_KEY,model='openai/gpt-oss-20b')

output_parser = StrOutputParser()

#crate template 
template = ChatPromptTemplate([("system","you are a helpful AI Bot. your name is {name}"),
                                ("human","Hello, How are you doing?"),
                                ("ai","I am doing well thanks!"),
                                ("human","{user_input}"),
                                ])
#create chain pipe
chain = template | chat_model2 | output_parser
input = {"name":"Ashiesh","user_input":"Difference Between Java and Python?"}
result = chain.invoke(input) 

print(result)

chain1 = template | chat_model2 | output_parser
input1 = {"name":"Ashiesh","user_input":"Difference Between Java and Python?"}
result1 = chain.invoke(input1) 

print(result1)






#print(model_response.text)




#print(output_parser.invoke(model_response))