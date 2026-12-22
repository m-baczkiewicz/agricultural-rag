import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from llama_index.core import VectorStoreIndex, Settings, PromptTemplate
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore

load_dotenv()

app = FastAPI(title="RAG Backend API",
              description="API for querying documents with a local LLM")

              # CORS: allow the local React frontend to call the API.
              app.add_middleware(
                  CORSMiddleware,
                      allow_origins=["http://localhost:5173"],
                          allow_credentials=True,
                              allow_methods=["*"],
                                  allow_headers=["*"],
                                  )

                                  # Local models, configured once at startup.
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

                                                              # Strict prompt: answer only from the retrieved context, in Polish.
                                                              qa_prompt_template = (
                                                                  "You are an assistant answering questions based on the provided documents.\n"
                                                                      "Use ONLY the information from the context below. "
                                                                          "If the context does not contain the answer, reply exactly: "
                                                                              "'Nie wiem na podstawie dostarczonych dokumentow.' "
                                                                                  "Do not invent facts and do not use outside knowledge. "
                                                                                      "Always answer in Polish. "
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


                                                                                                              class QueryRequest(BaseModel):
                                                                                                                  question: str


                                                                                                                  @app.get("/")
                                                                                                                  def health_check():
                                                                                                                      return {"status": "API is running"}


                                                                                                                      @app.post("/ask")
                                                                                                                      def ask_question(request: QueryRequest):
                                                                                                                          if not request.question.strip():
                                                                                                                                  raise HTTPException(status_code=400, detail="Question cannot be empty")
                                                                                                                                      try:
                                                                                                                                              response = query_engine.query(request.question)
                                                                                                                                                      sources = [
                                                                                                                                                                  {
                                                                                                                                                                                  "file_name": node.metadata.get("file_name", "unknown"),
                                                                                                                                                                                                  "score": round(node.score, 3) if node.score else None,
                                                                                                                                                                                                              }
                                                                                                                                                                                                                          for node in response.source_nodes
                                                                                                                                                                                                                                  ]
                                                                                                                                                                                                                                          return {"answer": str(response), "sources": sources}
                                                                                                                                                                                                                                              except Exception as e:
                                                                                                                                                                                                                                                      raise HTTPException(status_code=500, detail=str(e))
                                                                                                                                                                                                                                                      