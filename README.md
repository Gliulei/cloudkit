# CloudKit

> 一站式跨云平台 ECS 实例管理工具  
> 统一操作阿里云、腾讯云、华为云、AWS、Google Cloud 等主流云厂商的云服务器

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)]()

---

## 📌 介绍

CloudKit 是一个基于 Python 开发的多云基础设施管理工具，旨在通过**统一的抽象接口**简化在不同云服务商（如阿里云 ECS、腾讯云 CVM、AWS EC2 等）上创建、查询和管理云服务器实例的复杂流程。

无论您是 DevOps 工程师、SRE 还是云架构师，CloudKit 都能帮助您：
- **避免重复学习**各云平台 SDK
- **统一配置与脚本**，实现跨云自动化
- **快速切换或混合使用**多个云厂商

### ✅ 当前支持的云平台
- 阿里云（Alibaba Cloud）
- 腾讯云（Tencent Cloud）
- 华为云（Huawei Cloud）
- AWS（Amazon Web Services）
- Google Cloud Platform（GCP）

---

### 快速开始
1. 安装 CloudKit
```bash
pip install cloudkit
```
2. 命令行初始化配置文件
```bash
cloudkit config
```
3. 设置默认
$ cloudkit config default-provider aws
✅ 默认云厂商已设置为: aws

# 查看
$ cloudkit config default-provider
当前默认云厂商: aws


3. 创建实例
```bash
cloudkit create-instance --provider aliyun --instance-type ecs.g6.large --image-id ubuntu_20_04_x64_20G_alibase_20210420.vhd --host-name my-instance 
```
4. 查询实例
```bash
cloudkit list
```
5. 删除实例
```bash
cloudkit delete --provider aliyun --instance-id i-1234567890abcdef0 
```
cloudkit config 默认进入交互式配置向导（wizard）  cloudkit config wizard 手动启动向导  cloudkit config list 查看所有配置状态  cloudkit config default-provider 查看当前默认厂商  cloudkit config default-provider aws 设置默认为 aws  cloudkit list-instances 列出实例  cloudkit create-instance 创建实例  cloudkit delete-instance 删除实例  cloudkit version 查看版本
## 🏗️ 软件架构

CloudKit 采用清晰的分层与模块化设计，便于维护与扩展：
