# -*- coding: utf-8 -*-
# owner: shenyi

class DeleteResponse:
    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message

    def __str__(self):
        return f"DeleteResponse(status_code={self.status_code}, message={self.message})"

    def __repr__(self):
        return f"DeleteResponse(status_code={self.status_code}, message={self.message})"
    
class CreateResponse:
    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message

    def __str__(self):
        return f"CreateResponse(status_code={self.status_code}, message={self.message})"

    def __repr__(self):
        return f"CreateResponse(status_code={self.status_code}, message={self.message})"
    
class InstanceTypeResponse:
    def __init__(self, status_code, message, instance_spec):
        self.status_code = status_code
        self.message = message
        self.instance_spec = instance_spec

class AvaliableInstanceTypeResponse:
    def __init__(self, status_code, message, instance_spec):
        self.status_code = status_code
        self.message = message
        self.instance_spec = instance_spec