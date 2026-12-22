from llama_index.core import VectorStoreIndex, Settings, PromptTemplate
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
import os
from dotenv import load_dotenv

load_dotenv()

Settings.llm = Ollama(model="qwen2.5-coder:7b", request_timeout=360.0)
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-m3")

vector_store = PGVectorStore.from_params(
    database=os.getenv("PG_DB"),
        host=os.getenv("PG_HOST"),
            password=os.getenv("PG_PASS"),
                port=os.getenv("PG_PORT"),
                    user=os.getenv("PG_USER"),
                        table_name="document_vectors",
                            embed_dim=1024,
                            )

                            index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

                            # Strict prompt: the model may only use the retrieved context.
                            qa_prompt_template = (
                                "You are an assistant answering questions based on the provided documents.\n"
                                    "Use ONLY the information from the context below. "
                                        "If the context does not contain the answer, reply exactly: "
                                            "'I don't know based on the provided documents.' "
                                                "Do not invent facts and do not use outside knowledge. "
                                                    "When you mention a file path, quote it exactly as it appears in the context.\n"
                                                        "--------------------\n"
                                                            "Context:\n{context_str}\n"
                                                                "--------------------\n"
                                                                    "Question: {query_str}\n"
                                                                        "Answer: "
                                                                        )
                                                                        qa_prompt = PromptTemplate(qa_prompt_template)

                                                                        query_engine = index.as_query_engine(similarity_top_k=4)
                                                                        query_engine.update_prompts({"response_synthesizer:text_qa_template": qa_prompt})

                                                                        print("RAG ready. Ask a question (type 'exit' to quit).")
                                                                        while True:
                                                                            pytanie = input("\nQuestion: ")
                                                                                if pytanie.lower() == "exit":
                                                                                        break
                                                                                            odpowiedz = query_engine.query(pytanie)
                                                                                                print(f"\nAnswer:\n{odpowiedz}")
                                                                                                    print("\n--- Sources ---")
                                                                                                        for node in odpowiedz.source_nodes:
                                                                                                                print("- " + node.metadata.get("file_name", "unknown") +
                                                                                                                              f" (score: {node.score:.3f})")
                                                                                                                              