# -*- coding: utf-8 -*-
# owner: shenyi

from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client
from core import access_key_id, access_key_secret

class Client:
    
    @staticmethod
    def cvm_client(region):
        cred = credential.Credential(secret_id=access_key_id, secret_key=access_key_secret)
        client = cvm_client.CvmClient(cred, region)
        return client