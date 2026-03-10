from fastapi import FastAPI
from pydantic import BaseModel
from llama_index.core import VectorStoreIndex, Document, Settings
# 导入百炼 (DashScope) 的专门模块
from llama_index.llms.dashscope import DashScope
from llama_index.embeddings.dashscope import DashScopeEmbedding
import os

app = FastAPI(title="我的极速 RAG 服务 (百炼 Qwen 版)", description="使用 qwen-max 和 text-embedding-v3 构建")

KNOWLEDGE_BASE = """
极速AI公司成立于2026年，位于亚洲。
我们的核心产品是“闪电RAG”，可以帮助小白在15分钟内上线自己的AI服务。
我们的退款政策是：一经售出，概不退换，但提供终身技术支持。
"""

index = None
query_engine = None

@app.on_event("startup")
def startup_event():
    global index, query_engine
    
    # 1. 获取百炼的 API Key (从环境变量读取)
    api_key = os.environ.get("DASHSCOPE_API_KEY")
    if not api_key:
        raise ValueError("启动失败：未在环境变量中找到 DASHSCOPE_API_KEY！")

    # 2. 【核心修改】替换全局默认模型
    # 配置大语言模型为百炼的 qwen-max
    Settings.llm = DashScope(
        model_name="qwen-max", 
        api_key=api_key
    )
    
    # 配置向量模型为百炼的 text-embedding-v3
    Settings.embed_model = DashScopeEmbedding(
        model_name="text-embedding-v3", 
        api_key=api_key
    )

    # 3. 注入数据，构建索引
    # 此时，LlamaIndex 会自动调用 text-embedding-v3 把文本转成向量
    docs =[Document(text=KNOWLEDGE_BASE)]
    index = VectorStoreIndex.from_documents(docs)
    
    # 4. 构建查询引擎
    # 此时，LlamaIndex 会自动使用 qwen-max 作为回答问题的引擎
    query_engine = index.as_query_engine()

class QueryRequest(BaseModel):
    question: str

@app.post("/chat")
def chat_with_rag(req: QueryRequest):
    response = query_engine.query(req.question)
    return {"question": req.question, "answer": str(response)}

@app.get("/")
def root():
    return {"message": "服务运行正常！大模型：qwen-max，向量模型：text-embedding-v3。请访问 /docs 进行测试。"}