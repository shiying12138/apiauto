

import requests


class RequestUtils:
    def __init__(self):
        pass
        
    def send_request(self,**kwargs):
        res= requests.request(**kwargs)
        return res