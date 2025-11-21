import os
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
import httpx
from langchain_community.vectorstores import Chroma 
from chromadb import Client as ChromaClient
from chromadb.config import Settings

client = httpx.Client(verify=False)

# Set tiktoken cache directory (fix escape sequence)
tiktoken_cache_dir = r"C:\IACValidator\tiktoken_cache"
os.environ["TIKTOKEN_CACHE_DIR"] = tiktoken_cache_dir

# LLM and Embedding model setup (using user's working config)
llm = ChatOpenAI(
    base_url=os.getenv("LLM_BASE_URL", "https://genailab.tcs.in"),
    model=os.getenv("LLM_MODEL", "genailab-maas-gpt-4o"),
    api_key=os.getenv("LLM_API_KEY", "sk-sKLNttTxMZzH061NtgXR7w"),
    http_client=client
)

embedding_model = OpenAIEmbeddings(
    base_url=os.getenv("LLM_BASE_URL", "https://genailab.tcs.in"),
    model=os.getenv("EMBEDDING_MODEL", "azure/genailab-maas-text-embedding-3-large"),
    api_key=os.getenv("LLM_API_KEY", "sk-sKLNttTxMZzH061NtgXR7w"),
    http_client=client
)

# ChromaDB setup with persistent storage
db_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'chromadb_data'))
chroma_client = ChromaClient(Settings(persist_directory=db_dir))
collection = chroma_client.get_or_create_collection(name="iac_docs")

# Store IaC file chunks in ChromaDB

def store_iac_in_chroma(iac_files):
    for file in iac_files:
        text = file['content']
        embedding = embedding_model.embed_query(text)
        collection.add(
            ids=[file['filename']],
            documents=[text],
            embeddings=[embedding],
            metadatas=[{"filename": file['filename']}]
        )

# Retrieve context from ChromaDB for an issue

def retrieve_context(issue):
    query = issue['description']
    embedding = embedding_model.embed_query(query)
    results = collection.query(
        query_embeddings=[embedding],
        n_results=2
    )
    docs = [doc for doc in results['documents'][0]] if results['documents'] else []
    return '\n'.join(docs)

# RAG pipeline: validate, report, and fix with LLM

def get_remediation_suggestions(iac_files, issues, user_prompt=None):
    store_iac_in_chroma(iac_files)
    suggestions = []
    for issue in issues:
        context = retrieve_context(issue)
        prompt = (
            f"You are an expert in IaC. For each issue, reply in this format:\n"
            f"1. File: <filename>\n2. Suggestion: <one simple sentence>\n3. Remediation: <one simple sentence>\n4. Code Diff: <clean code diff only, no extra text>\n"
            f"IaC Issue: {issue['description']} in {issue['file']}\nContext:\n{context}\n"
        )
        if user_prompt:
            prompt += f"User prompt: {user_prompt}\n"
        prompt += "Respond ONLY in the requested format."
        response = llm.invoke(prompt)
        suggestions.append({
            'file': issue['file'],
            'rule_id': issue['rule_id'],
            'suggestion': response.content
        })
    return suggestions

# Get agent remediation based on user prompt

def get_agent_remediation(iac_files, issues, user_prompt):
    prompt_lower = user_prompt.strip().lower()
    filtered_issues = []
    # Only send to LLM if prompt matches file, issue description, or is found in IaC file content
    for issue in issues:
        file_content = next((f['content'] for f in iac_files if f['filename'] == issue['file']), '')
        if prompt_lower and (
            prompt_lower in issue['file'].lower() or
            prompt_lower in issue['description'].lower() or
            prompt_lower in file_content.lower()
        ):
            filtered_issues.append(issue)
    # If no match, do not show any result
    if not filtered_issues:
        return []
    suggestions = []
    for issue in filtered_issues:
        context = retrieve_context(issue)
        prompt = (
            f"You are an expert in IaC. For this issue, reply in this format:\n"
            f"1. File: <filename>\n2. Suggestion: <one simple sentence>\n3. Remediation: <one simple sentence>\n4. Code Diff: <clean code diff only, no extra text>\n"
            f"IaC Issue: {issue['description']} in {issue['file']}\nContext:\n{context}\n"
            f"User prompt: {user_prompt}\n"
            "Respond ONLY in the requested format."
        )
        response = llm.invoke(prompt)
        suggestions.append({
            'file': issue['file'],
            'rule_id': issue['rule_id'],
            'suggestion': response.content
        })
    return suggestions
