import requests
import pytest
from requestUtils.requestUtils import RequestUtils



send_request=RequestUtils().send_request

# res=RequestUtils().send_request(method='get',url='http://127.0.0.1:9090/health')
# print(res.json())

class TestApiB:
    @pytest.fixture
    def token(self):
        data={
            "username":"admin",
            "password":"123456"
        }
        res=send_request(method='post',url='http://127.0.0.1:9090/api/login',json=data)
        res_json=res.json()
        token= res_json['data']['token']
        return token

    def test_loginB(self):
        data={
            "username":"admin",
            "password":"123456"
        }
        res=send_request(method='post',url='http://127.0.0.1:9090/api/login',json=data)
        res_json=res.json()
        print(res_json)
        assert res_json['code']==0
        assert res_json['message']=='登录成功'
        assert res_json['data']['token']!=''


    def test_profileB(self,token):
        res=send_request(method='get',url='http://127.0.0.1:9090/api/profile',headers={'Authorization':f'Bearer {token}'})
        res_json=res.json()
        print(res_json)
        
