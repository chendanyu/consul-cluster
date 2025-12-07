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