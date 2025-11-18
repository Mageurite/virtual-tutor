#!/usr/bin/env python3
"""
Test script for file upload functionality
"""
import requests
import json
from io import BytesIO

# Configuration
BASE_URL = "http://localhost:8203/api"
TEST_USER_EMAIL = "test@example.com"
TEST_USER_PASSWORD = "password123"

def test_file_upload():
    """Test the file upload endpoint"""
    print("=" * 60)
    print("Testing File Upload Functionality")
    print("=" * 60)
    
    # Step 1: Login to get JWT token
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
    print(f"✅ Login successful! Token: {token[:20]}...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Step 2: Create a test file
    print("\n[2] Creating test file...")
    test_file_content = b"This is a test PDF file content."
    test_file = BytesIO(test_file_content)
    test_file.name = "test_document.pdf"
    
    files = {'file': ('test_document.pdf', test_file, 'application/pdf')}
    data = {'session_id': ''}  # Empty for new session
    
    # Step 3: Upload the file
    print("\n[3] Uploading file...")
    upload_response = requests.post(
        f"{BASE_URL}/chat/upload",
        headers=headers,
        files=files,
        data=data
    )
    
    print(f"Status Code: {upload_response.status_code}")
    print(f"Response: {json.dumps(upload_response.json(), indent=2)}")
    
    if upload_response.status_code == 200:
        print("✅ File upload successful!")
        upload_data = upload_response.json()
        session_id = upload_data.get("session_id")
        
        # Step 4: Get user files
        print("\n[4] Getting user files list...")
        files_response = requests.get(
            f"{BASE_URL}/user_files",
            headers=headers
        )
        
        print(f"Status Code: {files_response.status_code}")
        print(f"Response: {json.dumps(files_response.json(), indent=2)}")
        
        if files_response.status_code == 200:
            print("✅ Successfully retrieved user files!")
        else:
            print(f"❌ Failed to retrieve user files")
    else:
        print(f"❌ File upload failed!")
        print(f"Error: {upload_response.text}")
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    test_file_upload()
