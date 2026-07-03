from langchain_groq import ChatGroq
from utils.helper import get_env
from utils.prompts import critic_prompt

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=get_env("GROQ_API_KEY"),
    temperature=0.3
)

def critic_agent(research_notes):
    prompt = critic_prompt(research_notes)
    response = llm.invoke(prompt)
    return response.content
