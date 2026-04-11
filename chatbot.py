import os
import time
from mistralai import Mistral


from mistralai.models.sdkerror import SDKError
from dotenv import load_dotenv

# RAG imports
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.embeddings.mistralai import MistralAIEmbedding

# Qdrant imports
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models

# ================== Setup ==================
load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")

if not api_key:
    print("MISTRAL_API_KEY not found. Chatbot cannot run.")
    exit()

client = Mistral(api_key=api_key)

retriever = None
rag_enabled = False

# ================== Qdrant Setup Variables ==================
# Connect to a Qdrant instance. For local testing, you can run Qdrant in-memory:
QDRANT_CLIENT = QdrantClient(":memory:")
COLLECTION_NAME = "mistral_rag_collection"
# The dimension must match the output dimension of the embedding model.
# Mistral-embed (v1) has an output dimension of 1024.
EMBEDDING_DIMENSION = 1024


# ================== RAG Setup: Load Your PDF/TEXT/JSON Files ==================
try:
    print("Initializing RAG with Qdrant...")

    # 1. Embedding model
    embed_model = MistralAIEmbedding(model_name="mistral-embed", api_key=api_key)

    # 2. Load ALL documents from the "rag_files" folder
    documents = SimpleDirectoryReader(r"rag_files").load_data()


    if not documents:
        print("No files found in rag_files folder. RAG disabled.")
    else:
        print(f"Loaded {len(documents)} documents.")

        # --- Qdrant Integration ---
        # 3. Initialize Qdrant Vector Store
        vector_store = QdrantVectorStore(
            client=QDRANT_CLIENT,
            collection_name=COLLECTION_NAME,
            # Create collection if it doesn't exist
            collection_config=models.VectorParams(
                size=EMBEDDING_DIMENSION, 
                distance=models.Distance.COSINE
            )
        )
        
        # 4. Create index using the Qdrant Vector Store
        index = VectorStoreIndex.from_documents(
            documents, 
            embed_model=embed_model,
            vector_store=vector_store
        )

        # 5. Create retriever
        retriever = index.as_retriever(similarity_top_k=3)
        rag_enabled = True
        print("RAG is active with Qdrant! Your documents are ready for use.")

except Exception as e:
    print(f"RAG setup failed: {e}")

# ================== Chatbot Loop ==================
print("\nWelcome to your AI Chatbot!")
print(f"RAG Status: {'ACTIVE' if rag_enabled else 'INACTIVE'}")
print("Place PDFs or text files in the 'rag_files' folder.")
print("Type 'exit' to quit.\n")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() == "exit":
        print("Chatbot: Goodbye!")
        break

    messages = []

    # ------------- RAG Logic -------------
    if rag_enabled:
        try:
            print("Retrieving relevant info from your documents...")
            retrieved_nodes = retriever.retrieve(user_input)
            context_text = "\n\n".join([n.get_content() for n in retrieved_nodes])
        except Exception as e:
            print(f"Retrieval error: {e}")
            context_text = ""

        system_prompt = (
            "You are a helpful assistant. Use the provided CONTEXT ONLY when relevant. "
            "If the context is not helpful, answer normally using your general knowledge."
        )

        augmented_input = f"""
        CONTEXT:
        {context_text}

        QUESTION:
        {user_input}
        """

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": augmented_input},
        ]
    else:
        messages = [{"role": "user", "content": user_input}]

    # ---------- LLM Response Logic ----------
    success = False
    attempts = 0
    max_attempts = 5

    while not success and attempts < max_attempts:
        attempts += 1
        model = "mistral-medium-latest"

        if attempts >= 2:
            model = "mistral-small"

        try:
            response = client.chat.complete(
                model=model,
                messages=messages
            )
            print("Chatbot:", response.choices[0].message.content)
            success = True

        except SDKError as e:
            if "429" in str(e):
                print("Retrying...")
                time.sleep(5)
            else:
                print("Error:", e)
                break

    if not success:
        print("Chatbot failed to respond. Try again later.")