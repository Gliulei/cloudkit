# -*- coding: utf-8 -*-
# owner: shenyi

from pydantic import BaseModel, Field

class Disk(BaseModel):
    size: int=Field(..., description="disk size")
    type: str=Field(..., description="disk type")
    device_name: str=Field(..., description="device name")

class CreateInstanceRequest(BaseModel):
    region_id: str=Field(..., description="region_id")
    host_name: str=Field(..., description="host name")
    instance_type : str=Field(..., description="instance type")
    image_id: str=Field(..., description="image id")
    data_disk: list[Disk]=Field(default='', description="data disk")
    launch_template_id: str=Field(default='', description="launch template id")
    launch_template_version: str=Field(default='', description="launch template version")
    internet_max_bandwidth_out: int=Field(default=0, description="公网带宽选项")
    vpc_id: str=Field(default=None, description="vpc_id")
    subnet_id: str=Field(default=None, description="子网id")
    password_inherit: bool=Field(default=True, description="password inherit")
    key_pair_name: str=Field(default=None, description="key_pair_name")


class DeleteInstanceRequest(BaseModel):
    region_id : str=Field(..., description="region_id")
    instance_id : str=Field(..., description="instance_id")
    zone_id: str=Field(default=None, description="zone_id")

class QueryInstanceRequest(BaseModel):
    pass

class InstanceTypeRequest(BaseModel):
    region_id: str=Field(..., description="region_id")
    zone_id: str=Field(..., description="zone_id")
    mini_cpu_core_count: str=Field(default=0, description="mini_cpu_core_count")
    mini_memory_size: str=Field(default=0, description="mini_memory_size")
    cpu_architecture: str=Field(default='x86', description="cpu_architecture")
    instance_type_families: str=Field(default='ecs.g6', description="实例规格族如ecs.g6")
    exclude_families: str=Field(default='', description="排除某些系列族")
    instance_category: str=Field(default=None, description="instance_category")
   
class AvailableInstanceTypeRequest(BaseModel):
    region_id: str=Field(..., description="region_id")
    zone_id: str=Field(..., description="zone_id")
    disk_category: str=Field(default=None, description="disk_category")