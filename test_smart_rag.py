#!/usr/bin/env python3
"""
Test intelligent RAG retrieval - only trigger for document-related queries
"""
import requests
import json

BASE_URL = "http://localhost:8203/api"
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "password123"

def test_smart_rag():
    print("=" * 70)
    print("Testing Intelligent RAG Retrieval")
    print("=" * 70)
    
    # Login
    print("\n[1] Logging in...")
    response = requests.post(f"{BASE_URL}/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    
    if response.status_code != 200:
        print(f"❌ Login failed: {response.status_code}")
        return
    
    token = response.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Logged in")
    
    # Test cases
    test_cases = [
        {
            "query": "hi",
            "should_use_rag": False,
            "description": "Simple greeting"
        },
        {
            "query": "hello",
            "should_use_rag": False,
            "description": "Another greeting"
        },
        {
            "query": "what is machine learning?",
            "should_use_rag": False,
            "description": "General question without document reference"
        },
        {
            "query": "文档里提到了什么关于Avatar并发架构的内容?",
            "should_use_rag": True,
            "description": "Explicit document reference (Chinese)"
        },
        {
            "query": "Phase II的核心目标是什么？",
            "should_use_rag": True,
            "description": "Question about uploaded document content"
        },
        {
            "query": "What did the document say about Guardrails?",
            "should_use_rag": True,
            "description": "Explicit document reference (English)"
        },
        {
            "query": "Can you explain the Avatar并发架构 based on my uploaded file?",
            "should_use_rag": True,
            "description": "Long question referencing uploaded file"
        }
    ]
    
    print("\n[2] Testing RAG trigger logic...\n")
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n--- Test {i}: {test['description']} ---")
        print(f"Query: {test['query']}")
        print(f"Expected RAG: {'YES' if test['should_use_rag'] else 'NO'}")
        
        # Make request (we'll check logs to see if RAG was used)
        response = requests.post(
            f"{BASE_URL}/chat/stream",
            headers=headers,
            data={"message": test['query']},
            stream=True
        )
        
        # Read first chunk to verify it works
        first_chunk = None
        for line in response.iter_lines():
            if line and line.decode('utf-8').startswith('data:'):
                first_chunk = line.decode('utf-8')[6:50]
                break
        
        if first_chunk:
            print(f"✅ Response started: {first_chunk}...")
        else:
            print(f"❌ No response received")
    
    print("\n" + "=" * 70)
    print("Testing completed! Check backend logs for RAG usage:")
    print("  tail -50 backend/logs/app.log | grep -E 'RAG|Skipping'")
    print("=" * 70)

if __name__ == "__main__":
    test_smart_rag()
