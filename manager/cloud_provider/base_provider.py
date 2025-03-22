# -*- coding: utf-8 -*-
# owner: shenyi

from dto.instance import *
from .cloud_response import *

class BaseProvider:
    
    @staticmethod
    async def create_instance(self, r: CreateInstanceRequest)-> CreateResponse:
        pass
    
    @staticmethod
    async def delete_instance(self, r: DeleteInstanceRequest)-> DeleteResponse:
        pass
    
    @staticmethod
    async def instance_types(self, r: InstanceTypeRequest)-> InstanceTypeResponse:
        pass
    
    @staticmethod
    async def available_instance_types(self, r: AvailableInstanceTypeRequest)-> AvaliableInstanceTypeResponse:
        pass