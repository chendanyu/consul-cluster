# consul 搭建



## 一、安装

1.1.下载

consul和Nomad一样，都是一个独立的二进制文件，下载后解压，并将其拷贝到/usr/local/bin/目录下即可。

从 https://releases.hashicorp.com/consul 下载，目前最新的 1.22.0

```
unzip consul_1.22.0_linux_amd64.zip
sudo mv consul /usr/local/bin/
```

1.2.端口规划

grpc_tls设置为-1，表示禁用gRPC TLS。

Server节点：

- Server1: 8500 (HTTP), 8600 (DNS), 8300 (Server RPC), 8301 (Serf LAN), 8302 (Serf WAN)
- Server2: 8501 (HTTP), 8601 (DNS), 8310 (Server RPC), 8311 (Serf LAN), 8312 (Serf WAN)
- Server3: 8502 (HTTP), 8602 (DNS), 8320 (Server RPC), 8321 (Serf LAN), 8322 (Serf WAN)

Client节点：

- Client1: 8503 (HTTP), 8603 (DNS), 8330 (Server RPC), 8331 (Serf LAN), 8332 (Serf WAN)
- Client2: 8504 (HTTP), 8604 (DNS), 8340 (Server RPC), 8341 (Serf LAN), 8342 (Serf WAN)

注意：Serf WAN端口在Server节点上用于WAN gossip，在Client节点上通常不需要，但为了统一配置，我们都指定。



1.3.启动集群：

/data/consul/start-cluster.sh

start-cluster.sh如下所示：

```
#!/bin/bash

echo "Starting Consul cluster..."

# 启动Server节点
echo "Starting Server1..."
consul agent -config-dir=/data/consul/consul-cluster/server1/config.json > /data/consul/consul-cluster/server1/consul.log 2>&1 &

echo "Starting Server2..."
consul agent -config-dir=/data/consul/consul-cluster/server2/config.json > /data/consul/consul-cluster/server2/consul.log 2>&1 &

echo "Starting Server3..."
consul agent -config-dir=/data/consul/consul-cluster/server3/config.json > /data/consul/consul-cluster/server3/consul.log 2>&1 &

echo "Waiting for server cluster to form..."
sleep 10

# 启动Client节点
echo "Starting Client1..."
consul agent -config-dir=/data/consul/consul-cluster/client1/config.json > /data/consul/consul-cluster/client1/consul.log 2>&1 &

echo "Starting Client2..."
consul agent -config-dir=/data/consul/consul-cluster/client2/config.json > /data/consul/consul-cluster/client2/consul.log 2>&1 &

echo "Consul cluster starting..."
echo "Check status with: consul members -http-addr=http://127.0.0.1:8500"
```

停止所有consul进程：

```
pkill consul
```



1.4.验证集群状态：

检查集群成员

consul members -http-addr=http://127.0.0.1:8500

Node     Address         Status  Type    Build   Protocol  DC   Partition  Segment
server1  127.0.0.1:8301  alive   server  1.22.0  2         dc1  default    <all>
server2  127.0.0.1:8311  alive   server  1.22.0  2         dc1  default    <all>
server3  127.0.0.1:8321  alive   server  1.22.0  2         dc1  default    <all>
client1  127.0.0.1:8331  alive   client  1.22.0  2         dc1  default    <default>
client2  127.0.0.1:8341  alive   client  1.22.0  2         dc1  default    <default>



检查Server节点状态

consul operator raft list-peers -http-addr=http://127.0.0.1:8500

检查节点服务

curl http://127.0.0.1:8500/v1/catalog/nodes

检查集群领导状态

curl http://127.0.0.1:8500/v1/status/leader



## 二、简单的http服务

见simple_app.py

```
安装依赖：
pip install Flask==2.3.3

conda activate qaanthing

指定端口（默认端口为5000）：
PORT=5000 python simple_app.py
PORT=5001 python simple_app.py

```


## 三、注册服务
仅用到标准的requests库。

python register_services.py

## 四、验证服务

检查Consul中所有服务的状态

仅用到标准的requests库。

python consul_check.py

会有类似如下输出：

服务 'flask-app' 有 2 个实例:
  ✅ 健康 flask-app-5000
    地址: unknown:unknown
    检查结果: 1/1 通过
    ✅ HTTP API Health Check: passing

  ❌ 不健康 flask-app-5001
    地址: unknown:unknown
    检查结果: 0/1 通过
    ❌ HTTP API Health Check: critical
        详情: Get "http://127.0.0.1:5001/health": dial tcp 127.0.0.1:5001: connect: connection refused
