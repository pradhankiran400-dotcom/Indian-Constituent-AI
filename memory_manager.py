from llama_index.core.memory import ChatMemoryBuffer


session_memory = {}

def get_or_create_memory(session_id: str):
    if session_id not in session_memory:
        session_memory[session_id] = ChatMemoryBuffer.from_defaults(token_limit=3000)
    return session_memory[session_id]