# -*- coding: utf-8 -*-
# owner: shenyi

import boto3

from core import access_key_id, access_key_secret, logger

class Client:
    
    def ec2_client(region):
        client = boto3.client('ec2',region_name=region, access_key_id=access_key_id, secret_access_key=access_key_secret)
        
        return client