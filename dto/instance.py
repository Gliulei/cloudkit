# -*- coding: utf-8 -*-
# owner: shenyi

from pydantic import BaseModel, Field

class CreateInstanceRequest(BaseModel):
    pass

class DeleteInstanceRequest(BaseModel):
    pass

class QueryInstanceRequest(BaseModel):
    pass

class InstanceTypeRequest(BaseModel):
    pass

class AvailableInstanceTypeRequest(BaseModel):
    pass