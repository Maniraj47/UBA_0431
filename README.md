# Knowledge Representation in AI Using Predicate Logic

A capstone project implementing a knowledge base system using predicate logic for mathematical reasoning and question answering.

## Features

- **Predicate Logic Engine**: Full backward chaining inference with unification
- **Mathematical Reasoning**: Built-in predicates for arithmetic, prime numbers, divisibility, etc.
- **Natural Language Processing**: Convert questions to logical queries
- **LLM Integration**: Optional Google Gemini integration for advanced question understanding
- **REST API**: FastAPI-based web service

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set environment variables:

```bash
export KR_API_KEY="changeme"  # Your custom API key (can be anything)
export GEMINI_API_KEY="your-gemini-key"  # Optional: from https://makersuite.google.com/app/apikey
```

3. Run the server:

```bash
python app.py
```

## Getting Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key and set it as `GEMINI_API_KEY` environment variable

**Note**: Gemini has a free tier with generous limits, perfect for development and demos!

## Usage

### Load Knowledge Base

```bash
curl -X POST http://localhost:8000/load_kb \
  -H "Authorization: Bearer changeme" \
  -H "Content-Type: application/json" \
  -d '{"text": "prime(7).\neven(10)."}'
```

### Ask Questions (Without LLM - Free)

```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer changeme" \
  -H "Content-Type: application/json" \
  -d '{"question": "Is 7 prime?", "use_llm": false}'
```

### Ask Questions (With Gemini - Requires API Key)

```bash
curl -X POST http://localhost:8000/ask \
  -H "Authorization: Bearer changeme" \
  -H "Content-Type: application/json" \
  -d '{"question": "Is 7 prime?", "use_llm": true}'
```

### Query with Predicates

```bash
curl -X POST http://localhost:8000/query \
  -H "Authorization: Bearer changeme" \
  -H "Content-Type: application/json" \
  -d '{"query": "sum(X,5,3)", "max_results": 10}'
```

## Built-in Mathematical Predicates

- `sum(X, A, B)` - X = A + B
- `product(X, A, B)` - X = A × B
- `greater(A, B)` - A > B
- `less(A, B)` - A < B
- `even(N)` - N is even
- `odd(N)` - N is odd
- `prime(N)` - N is prime
- `divisible(A, B)` - A is divisible by B

## Example Questions

- "Is 7 a prime number?"
- "What is the sum of 5 and 3?"
- "Is 10 greater than 5?"
- "Is 8 even?"

## Project Structure

- `app.py` - FastAPI web service
- `kr_engine.py` - Knowledge base and inference engine
- `kb_examples.txt` - Family relationship examples
- `math_examples.txt` - Mathematical knowledge examples