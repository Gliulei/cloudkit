# -*- coding: utf-8 -*-
# owner: shenyi


from manager.cloud_provider.base_provider import BaseProvider
from .client import Client
from dto.instance import *
from manager.cloud_provider.cloud_response import *
from manager.strategy import ExcludeInstanceFamilyStrategy
from core import logger
import json
from manager.strategy import *


from tencentcloud.cvm.v20170312 import models
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException


class Cvm(BaseProvider):
    
    @staticmethod
    async def create_instance(r: CreateInstanceRequest) -> CreateResponse:
        """

        CreateInstance
        Docs: https://console.cloud.tencent.com/api/explorer?Product=cvm&Version=2017-03-12&Action=RunInstances

        :param r:
        :return:
        """

        # 加载标签
        tags = []
        if r.tag:
            for tag in r.tag:
                tags.append({"Key": tag["key"], "Value": tag["value"]})
        data_disk = []
        for data in r.data_disk:
            size = r.request_disk_size if r.request_disk_size > data["size"] else data["size"]
            data_disk.append({"DiskSize": size, "DiskType": data["category"]})
        try:
            req = models.RunInstancesRequest()
            params = {
                "InstanceType": r.instance_type,
                # "SystemDisk": r.system_disk,
                "DataDisks": data_disk,
                "InstanceName": r.host_name,
                "HostName": r.host_name,
                "LaunchTemplate": {
                    "LaunchTemplateId": r.launch_template_id,
                    "LaunchTemplateVersion": int(r.launch_template_version)
                },
                "ImageId": r.image_id,
            }

            req.from_json_string(json.dumps(params))
            resp = Client.cvm_client(r.region_id).RunInstances(req)
            return CreateResponse(instance_ids=resp.InstanceIdSet)
        except Exception as e:
            logger.exception(e)

            return CreateResponse(status_code=500, message=str(e))

    # delete instance
    @staticmethod
    async def delete(r: DeleteInstanceRequest) -> DeleteResponse:
        """
        退还实例
        https://console.cloud.tencent.com/api/explorer?Product=cvm&Version=2017-03-12&Action=TerminateInstances

        :param r:
        :return:
        """

        try:
            req = models.TerminateInstancesRequest()
            params = {
                "InstanceIds": [
                    r.instance_id
                ],
                "ReleasePrepaidDataDisks": True
            }
            req.from_json_string(json.dumps(params))

            # 返回的resp是一个TerminateInstancesResponse的实例，与请求对象对应
            resp = Client.cvm_client(r.region_id).TerminateInstances(req)
            # 输出json格式的字符串回包
            return DeleteResponse()
        except TencentCloudSDKException as e:
            logger.exception(e)
            if e.code == "InvalidInstanceId.NotFound":
                status_code = 404
            else:
                status_code = 500

            return DeleteResponse(status_code=status_code, message=str(e))
    
    @staticmethod
    async def instance_types(r: InstanceTypeRequest) -> InstanceTypeResponse:
        """
        获取可用区的机型信息
        https://console.cloud.tencent.com/api/explorer?Product=cvm&Version=2017-03-12&Action=DescribeZoneInstanceConfigInfos

        :param r:
        :return:
        """
        filters = [
            {
                "Name": "instance-charge-type",
                "Values": ["POSTPAID_BY_HOUR"],
            }
        ]
        if r.zone_id:
            filters.append({
                "Name": "zone",
                "Values": [
                    r.zone_id
                ]
            })
        try:
            req = models.DescribeInstanceTypeConfigsRequest()
            params = {
                "Filters": filters
            }
            req.from_json_string(json.dumps(params))

            resp = Client.cvm_client(r.region_id).DescribeZoneInstanceConfigInfos(req)

            instance_type_list = resp.InstanceTypeQuotaSet
            res = []
            for instance_type in instance_type_list:
                
                if CpuStrategy.filter(instance_type.Cpu, r.mini_cpu_count) or MemoryStrategy.filter(instance_type.Memory, r.mini_memory_size):
                    continue

                instance_family = instance_type.InstanceFamily
                # 过滤cpu架构 ARM架构实例：标准型SR1、标准型SK1 x86架构实例：SA系列（使用AMD EPYC处理器）以及其他大多数常见机型
                if instance_family in ["SR1", "SK1"]:
                    cpu_architecture = "arm"
                else:
                    cpu_architecture = "x86"

                if r.cpu_architecture.lower() != cpu_architecture:
                    continue

                # 实例是否售卖。取值范围：SELL：表示实例可购买 SOLD_OUT：表示实例已售罄。
                if instance_type.Status == "SOLD_OUT":
                    continue

                res.append(InstanceType(
                    instance_type_id=instance_type.InstanceType,
                    cpu_core_count=instance_type.Cpu,
                    memory_size=instance_type.Memory,
                   # instance_type_family=instance_type.InstanceFamily,
                    cpu_architecture=cpu_architecture
                ))
            return InstanceTypeResponse(status_code=200, message="success", instance_spec=res)
        except Exception as e:
            logger.info(e)
            
            return InstanceTypeResponse(status_code=500, message=str(e))
        
        
    @staticmethod
    async def available_instance_types(r: AvailableInstanceTypeRequest) -> AvaliableZonesInstanceTypeResponse:
        """
        获取可用的机型
        https://console.cloud.tencent.com/api/explorer?Product=cvm&Version=2017-03-12&Action=DescribeInstanceTypeConfigs
        """
        
        return AvaliableZonesInstanceTypeResponse(status_code=200, message="success", instance_spec=[])
