import requests
import pytest
from requestUtils.requestUtils import RequestUtils
from common.read_testdata import read_testdata
import allure
import logging
logger=logging.getLogger(__name__)



send_request=RequestUtils().send_request

# res=RequestUtils().send_request(method='get',url='http://127.0.0.1:9090/health')
# print(res.json())

class TestApi():
    # @pytest.fixture
    # def token(self):
    #     data={
    #         "username":"admin",
    #         "password":"123456"
    #     }
    #     res=send_request(method='post',url='http://127.0.0.1:9090/api/login',json=data)
    #     res_json=res.json()
    #     token= res_json['data']['token']
    #     return token
    @pytest.mark.parametrize('test_data',read_testdata('test_data/data.yaml'))
    def test_login(self,test_data):
        res=send_request(method=test_data['request']['method'],url=test_data['request']['url'],json=test_data['request']['data'])
        res_json=res.json()
        print(res_json)
        assert res_json['code']==0
        assert res_json['message']=='登录成功'
        assert res_json['data']['token']!=''
        logger.info(f'登录成功，token为：{res_json["data"]["token"]}')


    # def test_profile(self,token):
    #     res=send_request(method='get',url='http://127.0.0.1:9090/api/profile',headers={'Authorization':f'Bearer {token}'})
    #     res_json=res.json()
    #     print(res_json)
        
