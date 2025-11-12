#!/usr/bin/env python3
"""
测试业主账号退出后立即用管理员账号登录的问题
"""

import requests
import json

# 测试配置
BASE_URL = "http://localhost:8088/api"
HEADERS = {'Content-Type': 'application/json'}

def test_login_switch():
    """测试账号切换登录"""
    
    print("=== 测试业主→管理员账号切换登录 ===")
    
    # 步骤1: 业主账号登录
    print("\n1. 业主账号登录...")
    owner_data = {
        "username": "zhangsan",
        "password": "123456"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", 
                               headers=HEADERS, 
                               data=json.dumps(owner_data))
        
        print(f"业主登录响应状态码: {response.status_code}")
        print(f"业主登录响应内容: {response.text}")
        
        if response.status_code == 200:
            owner_token = response.json().get('access_token')
            print(f"✅ 业主登录成功，Token: {owner_token[:20]}...")
        else:
            print(f"❌ 业主登录失败: {response.text}")
            return
            
    except Exception as e:
        print(f"❌ 业主登录请求失败: {e}")
        return
    
    # 步骤2: 模拟业主退出（清除token）
    print("\n2. 模拟业主退出...")
    print("清除认证token")
    
    # 步骤3: 立即用管理员账号登录
    print("\n3. 管理员账号登录...")
    admin_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", 
                               headers=HEADERS, 
                               data=json.dumps(admin_data))
        
        print(f"管理员登录响应状态码: {response.status_code}")
        print(f"管理员登录响应内容: {response.text}")
        
        if response.status_code == 200:
            admin_token = response.json().get('access_token')
            print(f"✅ 管理员登录成功，Token: {admin_token[:20]}...")
        else:
            print(f"❌ 管理员登录失败: {response.text}")
            
    except Exception as e:
        print(f"❌ 管理员登录请求失败: {e}")

if __name__ == "__main__":
    test_login_switch()