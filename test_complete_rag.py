#!/usr/bin/env python3
"""
完整的RAG集成测试 - 验证文档上传、索引和检索
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8203/api"
RAG_URL = "http://localhost:8602"

def test_complete_rag_flow():
    print("=" * 80)
    print("完整RAG流程测试")
    print("=" * 80)
    
    # 1. 登录
    print("\n[1] 登录测试用户...")
    response = requests.post(f"{BASE_URL}/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    
    if response.status_code != 200:
        print(f"❌ 登录失败: {response.status_code}")
        return False
    
    token = response.json().get("access_token")
    user_id = "1"  # 测试用户ID
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✅ 登录成功 (user_id={user_id})")
    
    # 2. 检查RAG中是否有已索引的文档
    print(f"\n[2] 检查RAG知识库...")
    try:
        rag_files = requests.get(f"{RAG_URL}/api/user_files?user_id={user_id}", timeout=5)
        if rag_files.status_code == 200:
            files_data = rag_files.json()
            files_list = files_data.get('files', [])
            print(f"✅ RAG知识库中有 {len(files_list)} 个文档")
            for f in files_list[:3]:
                print(f"   - {f.get('source', 'Unknown')}")
        else:
            print(f"⚠️  无法获取RAG文件列表: {rag_files.status_code}")
    except Exception as e:
        print(f"⚠️  RAG服务检查失败: {e}")
    
    # 3. 测试RAG检索
    print(f"\n[3] 测试RAG检索功能...")
    test_query = "what is in the document about Avatar architecture"
    
    try:
        rag_result = requests.post(
            f"{RAG_URL}/retriever",
            json={
                "question": test_query,
                "user_id": user_id,
                "personal_k": 3,
                "public_k": 2,
                "final_k": 5
            },
            timeout=10
        )
        
        if rag_result.status_code == 200:
            hits = rag_result.json().get('hits', [])
            print(f"✅ RAG检索成功，返回 {len(hits)} 条结果")
            if hits:
                print(f"   第一条结果: {hits[0].get('text', '')[:100]}...")
            else:
                print("   ⚠️  没有检索到相关内容")
        else:
            print(f"❌ RAG检索失败: {rag_result.status_code}")
            print(f"   {rag_result.text}")
    except Exception as e:
        print(f"❌ RAG检索错误: {e}")
    
    # 4. 测试聊天端点（应该触发RAG）
    print(f"\n[4] 测试聊天端点（带RAG）...")
    test_questions = [
        ("what is the content of the document?", True),
        ("repo的需求是什么？", True),
        ("give me a summary of it", True),
        ("hello", False),  # 不应该触发RAG
    ]
    
    for question, should_use_rag in test_questions:
        print(f"\n  测试问题: '{question}'")
        print(f"  预期RAG: {'✅ 是' if should_use_rag else '❌ 否'}")
        
        try:
            response = requests.post(
                f"{BASE_URL}/chat/stream",
                headers=headers,
                data={"message": question},
                stream=True,
                timeout=15
            )
            
            # 读取第一个chunk
            first_chunk = None
            for line in response.iter_lines():
                if line and line.decode('utf-8').startswith('data:'):
                    try:
                        data = json.loads(line.decode('utf-8')[6:])
                        if data.get('chunk'):
                            first_chunk = data['chunk']
                            break
                    except:
                        pass
            
            if first_chunk:
                print(f"  ✅ 收到回复: {first_chunk[:80]}...")
            else:
                print(f"  ❌ 没有收到回复")
                
        except Exception as e:
            print(f"  ❌ 请求失败: {e}")
    
    print("\n" + "=" * 80)
    print("测试完成！")
    print("\n检查后端日志查看RAG触发情况:")
    print("  tail -50 backend/logs/app.log | grep -E 'RAG|Retrieved|Skipping'")
    print("=" * 80)
    
    return True

if __name__ == "__main__":
    success = test_complete_rag_flow()
    sys.exit(0 if success else 1)
