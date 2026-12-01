import pytest


@pytest.fixture(scope='function')
def print_token():
    try:

        print("前置执行操作=============")
    
        yield
    finally:
        print("后置执行操作========")
       

@pytest.fixture(scope='function')
def print_tokennew():
    try:

        print("前置执行操作new=============")
    
        yield
    finally:
        print("后置执行操作new========")
       
        