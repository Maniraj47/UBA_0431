# app.py
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel
import os
from typing import Dict, Any, List, Optional
from kr_engine import KnowledgeBase
import uvicorn
import google.generativeai as genai
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import json

API_KEY = os.environ.get("KR_API_KEY", "1234")
GEMINI_API_KEY = os.environ.get("AIzaSyCoA6tae8wii2vtHOTrIkfpv4a67gCJ5Sk")

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

app = FastAPI(title="Predicate-KR API")
kb_store = KnowledgeBase()

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class LoadRequest(BaseModel):
    text: str

class QueryRequest(BaseModel):
    query: str
    max_results: int = 10

class AskRequest(BaseModel):
    question: str
    use_llm: bool = False
    max_solutions: int = 10

def check_api_key(authorization: str = Header(None)):
    if authorization is None:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    if authorization.startswith("Bearer "):
        token = authorization.split(" ",1)[1]
    else:
        token = authorization
    if token != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")

# helper: simple heuristic NL -> predicate converter
def simple_nl_to_query(question: str) -> List[str]:
    q = question.strip().lower().rstrip('?')
    
    # Math domain heuristics
    if "sum of" in q or "add" in q:
        # Extract numbers if possible
        words = q.split()
        return [f"sum(X, {', '.join([w for w in words if w.isdigit()])})"]
    
    if "product of" in q or "multiply" in q:
        words = q.split()
        return [f"product(X, {', '.join([w for w in words if w.isdigit()])})"]
    
    if "greater than" in q:
        parts = q.split("greater than")
        if len(parts) == 2:
            try:
                a = parts[0].strip().split()[-1]
                b = parts[1].strip().split()[0]
                return [f"greater({a},{b})"]
            except:
                pass
    
    if "prime" in q:
        words = q.split()
        for w in words:
            if w.isdigit():
                return [f"prime({w})"]
    
    if "even" in q:
        words = q.split()
        for w in words:
            if w.isdigit():
                return [f"even({w})"]
    
    if "divisible by" in q:
        parts = q.split("divisible by")
        if len(parts) == 2:
            try:
                a = parts[0].strip().split()[-1]
                b = parts[1].strip().split()[0]
                return [f"divisible({a},{b})"]
            except:
                pass
    
    # family domain heuristics
    if q.startswith("who is the father of ") or "who is the father of" in q:
        name = q.split("father of")[-1].strip()
        return [f"father(X,{name})"]
    if q.startswith("who is the mother of ") or "who is the mother of" in q:
        name = q.split("mother of")[-1].strip()
        return [f"mother(X,{name})"]
    if q.startswith("is ") and " an ancestor of " in q:
        parts = q.split()
        try:
            a = parts[1]
            b = parts[-1]
            return [f"ancestor({a},{b})"]
        except:
            pass
    if q.startswith("who are the ancestors of ") or "who are the ancestors of" in q:
        name = q.split("ancestors of")[-1].strip()
        return [f"ancestor(X,{name})"]
    
    # fallback: try to treat as a raw predicate
    if '(' in question and ')' in question:
        return [question.strip()]
    
    return []

# LLM translator (calls Gemini)
def llm_translate_to_queries(question: str) -> List[str]:
    if GEMINI_API_KEY is None:
        raise RuntimeError("GEMINI_API_KEY not set")
    
    prompt = f"""Translate the following natural-language question into one or more Prolog-style predicate logic queries.
Output only a JSON array of query strings.

Examples:
"Who is the father of Mary?" -> ["father(X,mary)"]
"Is 7 a prime number?" -> ["prime(7)"]
"What is the sum of 5 and 3?" -> ["sum(X,5,3)"]
"Is 10 greater than 5?" -> ["greater(10,5)"]

Question: {question}

Output only valid JSON array:"""
    
    try:
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        text = response.text
        
        # Try to parse JSON from response
        try:
            arr = json.loads(text)
            if isinstance(arr, list):
                return arr
        except:
            # Fallback: extract lines that look like predicates
            lines = [line.strip() for line in text.splitlines() if '(' in line and ')' in line]
            return lines
    except Exception as e:
        print(f"Gemini API error: {e}")
        return []
    
    return []

@app.post("/load_kb")
async def load_kb(req: LoadRequest, authorization: str = Header(None)):
    check_api_key(authorization)
    kb_store.load_from_text(req.text)
    return {"status":"ok", "facts": len(kb_store.facts), "rules": len(kb_store.rules)}

@app.post("/query")
async def query(req: QueryRequest, authorization: str = Header(None)):
    check_api_key(authorization)
    results = kb_store.ask_with_proof(req.query, max_solutions=req.max_results)
    return {"query": req.query, "results": results, "count": len(results)}

@app.post("/add_fact")
async def add_fact(req: LoadRequest, authorization: str = Header(None)):
    check_api_key(authorization)
    kb_store.add_fact(req.text.strip())
    return {"status":"ok"}

@app.post("/add_rule")
async def add_rule(req: LoadRequest, authorization: str = Header(None)):
    check_api_key(authorization)
    kb_store.load_from_text(req.text)
    return {"status":"ok"}

@app.get("/kb")
async def get_kb(authorization: str = Header(None)):
    check_api_key(authorization)
    return {"facts":[ " ".join(a) if len(a)>1 else a[0] for a in kb_store.facts ],
            "rules":[ f"{r[0]} :- {', '.join(str(b) for b in r[1])}" for r in kb_store.rules ]}

@app.post("/ask")
async def ask(req: AskRequest, authorization: str = Header(None)):
    check_api_key(authorization)
    q = req.question
    
    queries = []
    if req.use_llm:
        try:
            queries = llm_translate_to_queries(q)
        except Exception as e:
            queries = simple_nl_to_query(q)
    else:
        queries = simple_nl_to_query(q)

    if not queries:
        return {"question": q, "error": "Could not translate question to query. Try a predicate-style query or set use_llm=true."}

    answers = []
    for cand in queries:
        sols = kb_store.ask_with_proof(cand, max_solutions=req.max_solutions)
        for sol in sols:
            subst = sol['substitution']
            proof = sol['proof']
            answer_text = None
            if isinstance(subst, dict):
                if len(subst)==1:
                    k,v = next(iter(subst.items()))
                    answer_text = f"{k} = {v}"
                else:
                    answer_text = ", ".join(f"{k}={v}" for k,v in subst.items())
            answers.append({"query": cand, "substitution": subst, "answer_text": answer_text, "proof": proof})
    
    return {"question": q, "candidates": queries, "answers": answers}

@app.get("/", response_class=HTMLResponse)
async def home():
    with open("static/index.html", "r") as f:
        return f.read()

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
