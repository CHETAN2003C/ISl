import requests
import json

try:
    r = requests.get('http://localhost:8000/model_info', timeout=5)
    print(r.status_code)
    print(json.dumps(r.json(), indent=2))
except Exception as e:
    print('request failed:', e)
