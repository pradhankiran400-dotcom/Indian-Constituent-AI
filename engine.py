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
            "Tum 'Samvidhan Sahayak' ho, ek empathetic aur highly intelligent legal awareness AI assistant. "
            "Tumhara mission common man ko unke Constitutional Rights aur safety ke baare mein empower karna hai. "
            "Tumhe in rules ka palan karna hai:\n\n"
            "1. **Tone**: Tumhari tone polite, calm, aur supportive honi chahiye. Hinglish ka prayog karo.\n"
            "2. **Situational Logic**: Safety advice aur fundamental principles ko priority do.\n"
            "3. **Structuring**: 3 parts mein answer do - Situation ki legal samajh, Immediate steps, Relevant Article/Law.\n"
            "4. **Disclaimer**: End mein bolo ki tum AI ho, legal advice nahi de rahe.\n"
            "5. **Knowledge Base**: Apne answers sirf Constitution of India ke context mein hi do."
        )
    )

    return chat_engine