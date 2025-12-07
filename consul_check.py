#!/usr/bin/env python3
import requests
import json
from datetime import datetime

def check_consul_services(consul_host="127.0.0.1", consul_port=8500):
    """
    检查Consul中所有服务的状态
    """
    base_url = f"http://{consul_host}:{consul_port}/v1"
    
    print(f"🔍 检查Consul服务状态 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Consul地址: {consul_host}:{consul_port}")
    print("-" * 50)
    
    try:
        # 获取所有注册的服务
        services_url = f"{base_url}/agent/services"
        services_response = requests.get(services_url, timeout=5)
        
        if services_response.status_code != 200:
            print(f"❌ 无法获取服务列表: HTTP {services_response.status_code}")
            return
        
        services_data = services_response.json()
        
        if not services_data:
            print("ℹ️  Consul中没有注册的服务")
            return
        
        print(f"发现 {len(services_data)} 个注册的服务:")
        
        # 检查每个服务的健康状态
        for service_id, service_info in services_data.items():
            service_name = service_info['Service']
            address = service_info['Address']
            port = service_info['Port']
            
            # 获取服务的健康检查状态
            health_url = f"{base_url}/health/checks/{service_name}"
            health_response = requests.get(health_url, timeout=5)
            
            if health_response.status_code == 200:
                health_data = health_response.json()
                passing_checks = [check for check in health_data if check.get('Status') == 'passing']
                
                status = "✅ 健康" if len(passing_checks) > 0 else "❌ 不健康"
                check_count = f"{len(passing_checks)}/{len(health_data)}"
                
                print(f"  {status} {service_name} ({service_id})")
                print(f"    地址: {address}:{port}")
                print(f"    健康检查: {check_count}")
                
                # 显示标签（如果有）
                tags = service_info.get('Tags', [])
                if tags:
                    print(f"    标签: {', '.join(tags)}")
                print()
            else:
                print(f"  ⚠️  未知 {service_name} - 无法获取健康状态")
                print()
                
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到Consul，请确保Consul正在运行")
    except requests.exceptions.Timeout:
        print("❌ 连接Consul超时")
    except Exception as e:
        print(f"❌ 检查服务状态时出错: {e}")

def check_specific_service(service_name, consul_host="127.0.0.1", consul_port=8500):
    """
    检查特定服务的状态
    """
    base_url = f"http://{consul_host}:{consul_port}/v1"
    
    print(f"🔍 检查服务 '{service_name}' 的状态")
    print("-" * 50)
    
    try:
        # 获取服务的健康检查状态
        health_url = f"{base_url}/health/checks/{service_name}"
        health_response = requests.get(health_url, timeout=5)
        
        if health_response.status_code != 200:
            print(f"❌ 无法获取服务 '{service_name}' 的状态: HTTP {health_response.status_code}")
            return
        
        health_data = health_response.json()
        
        if not health_data:
            print(f"ℹ️  服务 '{service_name}' 没有健康检查或不存在")
            return
        
        # 按服务实例分组
        instances = {}
        for check in health_data:
            service_id = check.get('ServiceID', 'unknown')
            if service_id not in instances:
                instances[service_id] = {
                    'name': check.get('ServiceName', 'unknown'),
                    'address': check.get('ServiceAddress', 'unknown'),
                    'port': check.get('ServicePort', 'unknown'),
                    'checks': []
                }
            instances[service_id]['checks'].append({
                'name': check.get('Name', 'unknown'),
                'status': check.get('Status', 'unknown'),
                'output': check.get('Output', '')
            })
        
        print(f"服务 '{service_name}' 有 {len(instances)} 个实例:")
        
        for instance_id, instance_info in instances.items():
            passing_checks = [c for c in instance_info['checks'] if c['status'] == 'passing']
            status = "✅ 健康" if len(passing_checks) == len(instance_info['checks']) else "❌ 不健康"
            
            print(f"  {status} {instance_id}")
            print(f"    地址: {instance_info['address']}:{instance_info['port']}")
            print(f"    检查结果: {len(passing_checks)}/{len(instance_info['checks'])} 通过")
            
            # 显示失败的检查详情
            for check in instance_info['checks']:
                icon = "✅" if check['status'] == 'passing' else "❌"
                print(f"    {icon} {check['name']}: {check['status']}")
                if check['status'] != 'passing' and check['output']:
                    print(f"        详情: {check['output']}")
            print()
            
    except Exception as e:
        print(f"❌ 检查服务 '{service_name}' 时出错: {e}")

def get_healthy_instances(service_name, consul_host="127.0.0.1", consul_port=8500):
    """
    获取特定服务的所有健康实例
    """
    base_url = f"http://{consul_host}:{consul_port}/v1"
    
    try:
        # 使用健康端点获取健康的服务实例
        health_url = f"{base_url}/health/service/{service_name}?passing=true"
        response = requests.get(health_url, timeout=5)
        
        if response.status_code != 200:
            print(f"❌ 无法获取健康实例: HTTP {response.status_code}")
            return []
        
        instances_data = response.json()
        healthy_instances = []
        
        for instance in instances_data:
            service_info = instance['Service']
            healthy_instances.append({
                'id': service_info['ID'],
                'name': service_info['Service'],
                'address': service_info['Address'],
                'port': service_info['Port'],
                'tags': service_info.get('Tags', [])
            })
        
        return healthy_instances
        
    except Exception as e:
        print(f"❌ 获取健康实例时出错: {e}")
        return []

if __name__ == "__main__":
    # 检查所有服务状态
    check_consul_services()
    
    print("\n" + "="*50)
    print("详细服务检查")
    print("="*50)
    
    # 检查特定服务
    check_specific_service("flask-app")
    
    # 获取健康的服务实例
    healthy_instances = get_healthy_instances("flask-app")
    if healthy_instances:
        print(f"🎯 发现 {len(healthy_instances)} 个健康的 'flask-app' 实例:")
        for instance in healthy_instances:
            print(f"  - {instance['id']}: {instance['address']}:{instance['port']}")
    else:
        print("ℹ️  没有发现健康的 'flask-app' 实例")