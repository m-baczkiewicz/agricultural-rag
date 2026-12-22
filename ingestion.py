import os
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex, Settings
from llama_index.core.node_parser import MarkdownNodeParser
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
from dotenv import load_dotenv

load_dotenv()

# Local models: Qwen for generation, BGE-M3 for embeddings.
Settings.llm = Ollama(model="qwen2.5-coder:7b", request_timeout=360.0)
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-m3")

# PostgreSQL + pgvector connection (see docker-compose.yml).
vector_store = PGVectorStore.from_params(
    database=os.getenv("PG_DB"),
        host=os.getenv("PG_HOST"),
            password=os.getenv("PG_PASS"),
                port=os.getenv("PG_PORT"),
                    user=os.getenv("PG_USER"),
                        table_name="document_vectors",
                            embed_dim=1024,
                            )

                            storage_context = StorageContext.from_defaults(vector_store=vector_store)


                            def main():
                                data_dir = "./dane"
                                    if not os.path.isdir(data_dir) or not os.listdir(data_dir):
                                            print("Error: the './dane' folder is missing or empty. "
                                                          "Add your Markdown documents there first.")
                                                                  return

                                                                      print("Step 1: Loading Markdown files...")
                                                                          documents = SimpleDirectoryReader(data_dir).load_data()

                                                                              print("Step 2: Splitting documents into chunks...")
                                                                                  parser = MarkdownNodeParser()
                                                                                      nodes = parser.get_nodes_from_documents(documents)
                                                                                          print(f"Split into {len(nodes)} chunks.")

                                                                                              print("Step 3: Embedding chunks and saving them to pgvector...")
                                                                                                  VectorStoreIndex(nodes, storage_context=storage_context, show_progress=True)
                                                                                                      print("Done. Documents are indexed and ready to query.")


                                                                                                      if __name__ == "__main__":
                                                                                                          main()
                                                                                                          