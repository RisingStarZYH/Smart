import requests
import sys

BASE_URL = 'http://127.0.0.1:5000'

def test_index():
    try:
        resp = requests.get(BASE_URL)
        if resp.status_code == 200 and 'OODaiP' in resp.text:
            print("Index Page: OK")
        else:
            print(f"Index Page: Failed (Status: {resp.status_code})")
            sys.exit(1)
    except Exception as e:
        print(f"Index Page: Error ({e})")
        sys.exit(1)

def test_login_fail():
    try:
        data = {'nickname': 'test', 'password': 'wrong', 'server': 'server1'}
        resp = requests.post(f'{BASE_URL}/api/login', json=data)
        if resp.json().get('success') == False:
            print("Login Fail Test: OK")
        else:
            print("Login Fail Test: Failed")
    except Exception as e:
        print(f"Login Fail Test: Error ({e})")

def test_login_success():
    try:
        data = {'nickname': 'test_user', 'password': '123456', 'server': 'server1'}
        s = requests.Session()
        resp = s.post(f'{BASE_URL}/api/login', json=data)
        if resp.json().get('success') == True:
            print("Login Success Test: OK")
            
            # Check Chat access
            chat_resp = s.get(f'{BASE_URL}/chat')
            if chat_resp.status_code == 200 and 'test_user' in chat_resp.text:
                 print("Chat Page Access: OK")
            else:
                 print("Chat Page Access: Failed")
        else:
            print("Login Success Test: Failed")
    except Exception as e:
        print(f"Login Success Test: Error ({e})")

if __name__ == '__main__':
    print("Running Verification...")
    test_index()
    test_login_fail()
    test_login_success()
