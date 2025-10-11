# -*- coding: utf-8 -*-
# owner: shenyi

from manager.cloud_provider.base_provider import BaseProvider
from .client import Client
from dto.instance import *
from manager.cloud_provider.cloud_response import *
from manager.strategy import *
from core import logger
from manager.strategy import *


from huaweicloudsdkcore.exceptions import exceptions
from huaweicloudsdkecs.v2 import *

class Ecs(BaseProvider):
    
    @staticmethod
    async def create_instance(r: CreateInstanceRequest)-> CreateResponse:
     
    
        """ 创建云服务器(按需)

        Docs： https://console.huaweicloud.com/apiexplorer/#/openapi/ECS/sdk?api=CreatePostPaidServers

        :param r:
        :return:
        """
        try:
            request = CreatePostPaidServersRequest()

            # 标签
            server_tags = []
            if r.tag:
                for tag in r.tag:
                    server_tags.append(PostPaidServerTag(tag["key"], tag["value"]))

            # 加载数据盘
            data_volumes = []
            for d in r.data_disk:
                size = d["size"]
                data_volumes.append(PostPaidServerDataVolume(volumetype=d["category"].upper(), size=size))

            # 公网选项
            publicipServer = None
            if r.internet_max_bandwidth_out > 0:
                bandwidthEip = PostPaidServerEipBandwidth(
                    size=r.internet_max_bandwidth_out,
                    sharetype="PER"
                )
                eipPublicip = PostPaidServerEip(
                    iptype="5_bgp",
                    bandwidth=bandwidthEip
                )
                publicipServer = PostPaidServerPublicip(
                    eip=eipPublicip
                )

            server_body = PostPaidServer(
                flavor_ref=r.instance_type,
                image_ref=r.image_id,
                name=r.host_name,
                vpcid=r.vpc_id,
                key_name=None if r.password_inherit else r.key_pair_name,
                nics=[PostPaidServerNic(subnet_id=r.subnet_id)],
                root_volume=PostPaidServerRootVolume(volumetype="ESSD"),
                data_volumes=data_volumes,
                security_groups=[PostPaidServerSecurityGroup(r.security_group_id)],
                server_tags=server_tags,
                publicip=publicipServer

            )
            request.body = CreatePostPaidServersRequestBody(
                server=server_body
            )
            response = Client.ecs_client(r.region_id).create_post_paid_servers(request)

            return CreateResponse(instance_ids=response.servers_ids)

        except exceptions.ClientRequestException as e:
            logger.error(e)
            
            return CreateResponse(status_code=e.status_code, message=str(e))

    
    @staticmethod
    async def delete_instance(r: DeleteInstanceRequest)-> DeleteResponse:
        """
        删除云实例
        Docs https://console.huaweicloud.com/apiexplorer/#/openapi/ECS/sdk?api=DeleteServers
        :param r: DeleteInstanceRequest
        """
        try:
            request = DeleteServersRequest()
            listServersbody = [
                ServerId(
                    id=r.instance_id
                )
            ]
            request.body = DeleteServersRequestBody(
                servers=listServersbody,
                delete_volume=True,
                delete_publicip=True
            )
            response = Client.ecs_client(r.region_id).delete_servers(request)
            return DeleteResponse(status_code=200)
        except exceptions.ClientRequestException as e:
            logger.error(e)
            return DeleteResponse(status_code=e.status_code, message=str(e))
    @staticmethod
    async def instance_types(r: InstanceTypeRequest)-> InstanceTypeResponse:
       
        
        """ 获取ECS规格实例

        Docs: https://console.huaweicloud.com/apiexplorer/#/openapi/ECS/doc?api=ListFlavors

        :param r:
        :return:
        """
        try:
            request = ListFlavorsRequest()
            response = Client.ecs_client(r.region_id).list_flavors(request)
            res = []
            for flavor in response.flavors:

                # az content: "cond:operation:az":"cn-east-3a(normal),cn-east-3b(abandon)
                az = flavor.os_extra_specs.condoperationaz
                if az:
                    if "normal" in az or "promotion" in az:
                        status = "normal"
                    else:
                        status = "abandon"
                else:
                    status = flavor.os_extra_specs.condoperationstatus

                if status in ["abandon", "sellout", "obt"]:
                    continue

                # 过滤cpu分类
                instance_category = flavor.os_extra_specs.ecsperformancetype
                if r.instance_category and instance_category != r.instance_category:
                    continue

                # 过滤cpu架构 ecsinstance_architecture:该规格对应的CPU架构,且仅鲲鹏实例架构规格返回该字段 取值为arm64表示CPU架构为鲲鹏计算。
                architecture = flavor.os_extra_specs.ecsinstance_architecture
                cpu_architecture = architecture  if architecture else r.cpu_architecture.lower()
                if r.cpu_architecture.lower() not in cpu_architecture:
                    continue

                # 判断大小
                ram_size = flavor.ram / 1024  
                if CpuStrategy.filter(int(flavor.vcpus), r.mini_cpu_count) or MemoryStrategy.filter(ram_size, r.mini_memory_size):
                    continue
                
                if r.exclude_families:
                    if ExcludeInstanceFamilyStrategy.exclude(flavor.id, r.exclude_families):
                        continue

                res.append(InstanceType(
                    instance_type_id=flavor.id,
                    cpu_core_count=flavor.vcpus,
                    memory_size=ram_size,
                    cpu_architecture=cpu_architecture if cpu_architecture else "x86"
                ))

            return InstanceTypeResponse(instance_type=res)
        except exceptions.ClientRequestException as e:
            logger.error(e)
            
            return InstanceTypeResponse(status_code=e.status_code, message=str(e), instance_type=[])
            
    
    @staticmethod
    async def available_instance_types(r: AvailableInstanceTypeRequest)-> AvaliableZonesInstanceTypeResponse:
        """
        获取可用的云实例规格
        Docs https://console.huaweicloud.com/apiexplorer/#/openapi/ECS/sdk?api=ListFlavors
        :param r: AvailableInstanceTypeRequest
        """
        
        return AvaliableZonesInstanceTypeResponse(200, 'success', avaliable_zone=[])