#!/bin/bash

# Test script for Knowledge Representation API

API_URL="http://localhost:8000"
API_KEY="1234"

echo "=== Testing Knowledge Representation API ==="
echo ""

# Test 1: Load Math Knowledge
echo "1. Loading mathematical knowledge base..."
curl -s -X POST "$API_URL/load_kb" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "prime(2).\nprime(3).\nprime(5).\nprime(7).\nprime(11).\nprime(13).\neven(2).\neven(4).\neven(6).\neven(8).\neven(10)."
  }' | python3 -m json.tool
echo ""

# Test 2: Query - Is 7 prime?
echo "2. Query: Is 7 prime?"
curl -s -X POST "$API_URL/query" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "prime(7)"}' | python3 -m json.tool
echo ""

# Test 3: Ask - Sum of 5 and 3
echo "3. Question: What is the sum of 5 and 3?"
curl -s -X POST "$API_URL/query" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "sum(X,5,3)"}' | python3 -m json.tool
echo ""

# Test 4: Ask - Is 10 greater than 5?
echo "4. Question: Is 10 greater than 5?"
curl -s -X POST "$API_URL/query" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "greater(10,5)"}' | python3 -m json.tool
echo ""

# Test 5: Ask natural language
echo "5. Natural Language: Is 8 even?"
curl -s -X POST "$API_URL/ask" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question": "Is 8 even?", "use_llm": false}' | python3 -m json.tool
echo ""

# Test 6: View KB
echo "6. Current Knowledge Base:"
curl -s -X GET "$API_URL/kb" \
  -H "Authorization: Bearer $API_KEY" | python3 -m json.tool
echo ""

echo "=== All tests complete! ==="
