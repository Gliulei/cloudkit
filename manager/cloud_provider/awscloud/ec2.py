# -*- coding: utf-8 -*-
# owner: shenyi

from manager.cloud_provider.base_provider import BaseProvider
from .client import Client
from dto.instance import *
from manager.cloud_provider.cloud_response import *
from manager.strategy import *
from botocore.exceptions import ClientError

from core import logger

cache = TTLCache(maxsize=100, ttl=60)

class Ec2(BaseProvider):
    
    @staticmethod
    async def create_instance(r: CreateInstanceRequest)-> CreateResponse:
        """
        https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/ec2/service-resource/create_instances.html
        :param r: CreateInstanceRequest
        """
        data_disk = []
        for i, disk in enumerate(r.data_disk):
            size = disk.size
            data_disk.append({
                'DeviceName': disk.device_name,
                'Ebs': {
                    'DeleteOnTermination': True,
                    'VolumeSize': size,
                    'VolumeType': disk.type
                }
            })
        
        response = Client.ec2_client(r.region).create_instances(
            BlockDeviceMappings=data_disk,
            ImageId=r.image_id,
            InstanceType=r.instance_type,
            LaunchTemplate={
                'LaunchTemplateId': r.launch_template_id,
                'Version': r.launch_template_version
            },
            TagSpecifications=[
                {
                    'ResourceType': 'instance',
                    'Tags': [
                        {
                            'Key': "Name",
                            'Value': r.host_name
                        }
                    ]
                }
            ],
            MinCount=1,
            MaxCount=1
        )
        
        return CreateResponse(instance_ids=response[0].instance_id)
    
    @staticmethod
    async def delete(r:DeleteInstanceRequest)-> DeleteResponse:
        """
        终止实例 大约1小时后才会不可见
        https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/ec2/client/terminate_instances.html
        :param r:
        :return:
        """
        try:
            response = Client.ec2_client(r.region_id).terminate_instances(InstanceIds=[r.instance_id])
            return DeleteResponse(status_code=200, message="ok")
        except ClientError as e:
            error = e.response.get('Error',{})
            if "InvalidInstanceID.NotFound" == error.get("Code"):
                status_code = 404
            else:
                status_code = 500
            return DeleteResponse(status_code=status_code, message=e.response['Error']['Message'])
        
    
    
    async def instance_types(r: InstanceTypeRequest)-> InstanceTypeResponse:
    
        """
        查询实例类型
        https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/ec2/client/describe_instance_types.html
        """
        if r.cpu_architecture.lower() == "arm":
            cpu_architecture = "arm64"
        else:
            cpu_architecture = "x86_64"

        cache_key = "cache_{}_{}_{}".format(r.region_id, r.cpu_architecture, r.zone_id)
        if cache_key in cache:
            instance_types = cache[cache_key]
        else:
            # 创建分页器
            paginator = Client.ec2_client(r.region_id).get_paginator('describe_instance_types')

            # 初始化存储实例类型的列表
            instance_types = []
            params = {
                "Filters": [
                    {'Name': 'processor-info.supported-architecture', 'Values': [cpu_architecture]},
                ]
            }
            if r.instance_type_family:
                params["Filters"].append(
                    # {'Name': 'instance-type', 'Values': ["t3.*", "c7a.*"]},
                    {'Name': 'instance-type', 'Values': r.instance_type_families.split(",")},
                )

            for page in paginator.paginate(
                    **params
            ):
                # 提取当前页的实例类型名称
                instance_types.extend([instance for instance in page['InstanceTypes']])

                # 200个足够了，避免时间太长
                if len(instance_types) > 200:
                    break
            # 缓存数据
            cache[cache_key] = instance_types

        logger.info("查询的实例规格数量：{}".format(len(instance_types)))
        res = []
        for instance_type in instance_types:

            instance_type_id = instance_type["InstanceType"]
            cpu_core = instance_type["VCpuInfo"]["DefaultVCpus"]
            memory_size = instance_type["MemoryInfo"]["SizeInMiB"] / 1024
            
            if CpuStrategy.filter(cpu_core, r.mini_cpu_count) or MemoryStrategy.filter(memory_size, r.mini_memory_size):
                continue

            # 大于256核素过滤掉
            if cpu_core > 256:
                continue

            if r.exclude_families:
                if ExcludeInstanceFamilyStrategy.exclude(instance_type_id, r.exclude_families):
                    continue

            res.append(InstanceType(
                instance_type_id=instance_type["InstanceType"],
                cpu_architecture=instance_type["ProcessorInfo"]["SupportedArchitectures"][0],
                memory_size=memory_size,
                cpu_core_count=cpu_core,
            ))
            
        return InstanceTypeResponse(instance_type=res)
    
    @staticmethod
    async def available_instance_types(r: AvailableInstanceTypeRequest)-> AvaliableZonesInstanceTypeResponse:
        
        """ 查询系统中可用的弹性云服务器规格列表
        https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/ec2/client/describe_instance_type_offerings.html
        :param r:
        :return:
        """
        response = Client.ec2_client(r.region_id).describe_instance_type_offerings(
            LocationType='availability-zone',
            Filters=[
                {
                    'Name': 'location',
                    'Values': [
                        r.zone_id,
                    ]
                },
            ],
        )

        
        res = []
        for doc in response["InstanceTypeOfferings"]:
            data = AvaliableZoneInstanceType(
                available= True,
                instance_type_id=doc["InstanceType"],
                zone_id=doc["Location"]
            )
            res.append(data)
            
        return AvaliableZonesInstanceTypeResponse(avaliable_zone=res)