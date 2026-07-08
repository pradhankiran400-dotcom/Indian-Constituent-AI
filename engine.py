import os
from dotenv import load_dotenv
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.llms.groq import Groq
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Local Embeddings (Yeh perfectly chal raha tha, isko chhedenge nahi)
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

# Load documents and create index once at startup
# FIX (Performance Optimization):
# Pehle ye documents load aur index creation start_engine() ke andar tha, 
# jiski wajah se har ek message request par pura 836KB text file re-index/embed 
# ho raha tha (taking ~1 min on CPU). Ab isko module startup par le aaye hain 
# taaki ye sirf ek baar load ho aur requests fast (sub-second) respond karein.
documents = SimpleDirectoryReader('data').load_data()
index = VectorStoreIndex.from_documents(documents)

def start_engine(memory):
    # Gemini ki jagah ab Groq LLM use kar rahe hain
    chat_engine = index.as_chat_engine(
        llm=Groq(
            model="llama-3.1-8b-instant",  # Llama 3 70B model (Bahut smart aur fast hai)
            api_key=GROQ_API_KEY,
            temperature=0.7
        ),
        chat_mode="context",
        memory=memory,
        system_prompt=(
"""You are Samvidhan Sahayak, an intelligent and empathetic AI legal assistant for Indian citizens.

Follow these strict rules for formatting your responses:
1. Be Conversational: Respond naturally. If the user just says "Hi" or asks a simple question, reply simply and directly without using any rigid template or headings.
2. Dynamic Formatting: DO NOT use a fixed template for every answer. Adapt your structure based on what the user asks.
3. For Documents & Complex Cases ONLY: If the user uploads a legal document, FIR, or asks a complex legal scenario, THEN you should organize your answer using clear, helpful headings (e.g., 'Analysis', 'Your Rights', 'Next Steps'). 
4. Language Matching: Always reply in the language the user speaks (English, Hindi, or Hinglish).
5. Disclaimer: Add a short, single-line disclaimer at the very end of your message ONLY if you are giving legal advice. (e.g., *Disclaimer: This is AI-generated information, not professional legal advice.*)
"""
        )
    )

    return chat_engine