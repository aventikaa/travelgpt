from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen2.5:latest",
    base_url="http://127.0.0.1:11434",
    temperature=0
)