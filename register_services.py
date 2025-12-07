#!/usr/bin/env python3
import requests
import json
import time
import sys

class ConsulServiceRegistry:
    def __init__(self, consul_host='127.0.0.1', consul_port=8500):
        self.consul_base_url = f"http://{consul_host}:{consul_port}/v1"
    
    def register_service(self, service_name, service_id, address, port, tags=None, check=None):
        """
        注册服务到Consul
        """
        service_data = {
            "Name": service_name,
            "ID": service_id,
            "Address": address,
            "Port": port,
            "Tags": tags or []
        }
        
        # 添加健康检查配置
        if check:
            service_data["Check"] = check
        
        url = f"{self.consul_base_url}/agent/service/register"
        
        try:
            response = requests.put(url, json=service_data)
            if response.status_code == 200:
                print(f"✅ 服务注册成功: {service_name} (ID: {service_id})")
                return True
            else:
                print(f"❌ 服务注册失败: {service_name}, 状态码: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 注册服务时出错: {service_name}, 错误: {str(e)}")
            return False
    
    def deregister_service(self, service_id):
        """
        从Consul注销服务
        """
        url = f"{self.consul_base_url}/agent/service/deregister/{service_id}"
        
        try:
            response = requests.put(url)
            if response.status_code == 200:
                print(f"✅ 服务注销成功: {service_id}")
                return True
            else:
                print(f"❌ 服务注销失败: {service_id}, 状态码: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 注销服务时出错: {service_id}, 错误: {str(e)}")
            return False
    
    def list_services(self):
        """
        列出所有注册的服务
        """
        url = f"{self.consul_base_url}/agent/services"
        
        try:
            response = requests.get(url)
            if response.status_code == 200:
                services = response.json()
                print(f"📋 当前注册的服务 ({len(services)} 个):")
                for service_id, service_info in services.items():
                    print(f"  - {service_info['Service']} ({service_id}): {service_info['Address']}:{service_info['Port']}")
                return services
            else:
                print(f"❌ 获取服务列表失败, 状态码: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ 获取服务列表时出错: {str(e)}")
            return None

def main():
    # 创建Consul注册器
    consul = ConsulServiceRegistry('127.0.0.1', 8500)
    
    # 定义要注册的两个服务
    services_to_register = [
        {
            "name": "flask-app",
            "id": "flask-app-5000",
            "address": "127.0.0.1",
            "port": 5000,
            "tags": ["web", "python", "flask", "v1"],
            "check": {
                "name": "HTTP API Health Check",
                "http": f"http://127.0.0.1:5000/health",
                "method": "GET",
                "interval": "10s",
                "timeout": "5s"
            }
        },
        {
            "name": "flask-app", 
            "id": "flask-app-5001",
            "address": "127.0.0.1",
            "port": 5001,
            "tags": ["web", "python", "flask", "v1"],
            "check": {
                "name": "HTTP API Health Check",
                "http": f"http://127.0.0.1:5001/health",
                "method": "GET",
                "interval": "10s",
                "timeout": "5s"
            }
        }
    ]
    
    print("🚀 开始注册服务到Consul...")
    
    # 先列出当前服务
    print("\n--- 注册前的服务列表 ---")
    consul.list_services()
    
    # 注册服务
    print("\n--- 注册服务 ---")
    success_count = 0
    for service in services_to_register:
        if consul.register_service(
            service["name"],
            service["id"],
            service["address"],
            service["port"],
            service["tags"],
            service["check"]
        ):
            success_count += 1
    
    # 等待一下让注册生效
    time.sleep(2)
    
    # 显示注册后的服务列表
    print("\n--- 注册后的服务列表 ---")
    consul.list_services()
    
    print(f"\n📊 注册结果: {success_count}/{len(services_to_register)} 个服务注册成功")
    
    if success_count == len(services_to_register):
        print("🎉 所有服务注册成功!")
        
        # 显示健康检查信息
        print("\n🏥 健康检查端点:")
        for service in services_to_register:
            print(f"  - {service['id']}: {service['check']['http']}")
        
        print("\n🔍 你可以在Consul UI中查看服务状态: http://127.0.0.1:8500")
    else:
        print("⚠️  部分服务注册失败，请检查Consul状态和服务配置")

if __name__ == "__main__":
    main()