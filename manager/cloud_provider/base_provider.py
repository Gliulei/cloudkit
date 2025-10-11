# -*- coding: utf-8 -*-
# owner: shenyi

from dto.instance import *
from .cloud_response import *

class BaseProvider:
    
    @staticmethod
    async def create_instance(r: CreateInstanceRequest)-> CreateResponse:
        pass
    
    @staticmethod
    async def delete_instance(r: DeleteInstanceRequest)-> DeleteResponse:
        pass
    
    @staticmethod
    async def instance_types(r: InstanceTypeRequest)-> InstanceTypeResponse:
        pass
    
    @staticmethod
    async def available_instance_types(r: AvailableInstanceTypeRequest)-> AvaliableZonesInstanceTypeResponse:
        pass