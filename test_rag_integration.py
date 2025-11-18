#!/usr/bin/env python3
"""
Test script for RAG integration with file upload and chat
"""
import requests
import json
from io import BytesIO

# Configuration
BASE_URL = "http://localhost:8203/api"
RAG_URL = "http://localhost:8602"
TEST_USER_EMAIL = "test@example.com"
TEST_USER_PASSWORD = "password123"

def test_rag_integration():
    """Test complete RAG integration flow"""
    print("=" * 70)
    print("Testing RAG Integration with File Upload and Chat")
    print("=" * 70)
    
    # Step 1: Login
    print("\n[1] Logging in...")
    login_response = requests.post(
        f"{BASE_URL}/login",
        json={
            "email": TEST_USER_EMAIL,
            "password": TEST_USER_PASSWORD
        }
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        print(f"Response: {login_response.text}")
        return
    
    token = login_response.json().get("access_token")
    print(f"✅ Login successful!")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Step 2: Create a test PDF with some content
    print("\n[2] Creating test PDF content...")
    test_content = """Machine Learning Tutorial
    
    What is Machine Learning?
    Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed.
    
    Types of Machine Learning:
    1. Supervised Learning - Learning from labeled data
    2. Unsupervised Learning - Finding patterns in unlabeled data
    3. Reinforcement Learning - Learning through trial and error
    
    Key Concepts:
    - Training Data: The dataset used to train the model
    - Features: Input variables used to make predictions
    - Labels: Output variables we want to predict
    - Model: The mathematical representation learned from data
    """
    
    test_file = BytesIO(test_content.encode('utf-8'))
    test_file.name = "ml_tutorial.txt"
    
    # Step 3: Upload file
    print("\n[3] Uploading file to backend...")
    files = {'file': ('ml_tutorial.txt', test_file, 'text/plain')}
    data = {'session_id': ''}
    
    upload_response = requests.post(
        f"{BASE_URL}/chat/upload",
        headers=headers,
        files=files,
        data=data
    )
    
    print(f"Status Code: {upload_response.status_code}")
    upload_data = upload_response.json()
    print(f"Response: {json.dumps(upload_data, indent=2)}")
    
    if upload_response.status_code != 200:
        print(f"❌ File upload failed!")
        return
    
    print(f"✅ File uploaded successfully!")
    
    if upload_data.get("rag_indexed"):
        print(f"✅ Document indexed in RAG!")
    else:
        print(f"⚠️  RAG indexing status: {upload_data.get('rag_error', 'Unknown')}")
    
    session_id = upload_data.get("session_id")
    
    # Step 4: Wait a moment for indexing
    print("\n[4] Waiting for RAG indexing...")
    import time
    time.sleep(2)
    
    # Step 5: Ask a question about the uploaded document
    print("\n[5] Asking question about uploaded content...")
    question = "What are the three types of machine learning?"
    
    print(f"Question: {question}")
    print("Streaming response:")
    print("-" * 70)
    
    response = requests.post(
        f"{BASE_URL}/chat/stream",
        headers=headers,
        data={
            "message": question,
            "session_id": session_id
        },
        stream=True
    )
    
    full_response = ""
    for line in response.iter_lines():
        if line:
            line_str = line.decode('utf-8')
            if line_str.startswith('data: '):
                try:
                    data = json.loads(line_str[6:])
                    if 'chunk' in data:
                        chunk = data['chunk']
                        print(chunk, end='', flush=True)
                        full_response += chunk
                except json.JSONDecodeError:
                    pass
    
    print("\n" + "-" * 70)
    
    # Step 6: Test RAG retrieval directly
    print("\n[6] Testing direct RAG retrieval...")
    
    # Get user ID from login
    user_response = requests.get(
        f"{BASE_URL}/user",
        headers=headers
    )
    
    if user_response.status_code == 200:
        user_id = user_response.json().get("id")
        
        rag_response = requests.post(
            f"{RAG_URL}/retriever",
            json={
                "question": question,
                "user_id": str(user_id),
                "personal_k": 3,
                "public_k": 2,
                "final_k": 5
            }
        )
        
        if rag_response.status_code == 200:
            rag_data = rag_response.json()
            hits = rag_data.get('hits', [])
            print(f"✅ RAG returned {len(hits)} results:")
            for i, hit in enumerate(hits[:3], 1):
                print(f"\n  {i}. {hit.get('text', '')[:100]}...")
        else:
            print(f"❌ RAG retrieval failed: {rag_response.status_code}")
    
    print("\n" + "=" * 70)
    print("Test completed!")
    print("=" * 70)
    
    # Summary
    print("\n📊 Summary:")
    print(f"  - File upload: {'✅' if upload_response.status_code == 200 else '❌'}")
    print(f"  - RAG indexing: {'✅' if upload_data.get('rag_indexed') else '⚠️'}")
    print(f"  - Chat response: {'✅' if full_response else '❌'}")
    print(f"  - Response contains context: {'✅' if 'supervised' in full_response.lower() or 'unsupervised' in full_response.lower() else '❓'}")

if __name__ == "__main__":
    test_rag_integration()
