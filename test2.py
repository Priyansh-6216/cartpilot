import urllib.request, json
data = {"product_name": "Tito's Vodka", "quantity": 1}
data_bytes = json.dumps(data).encode('utf-8')
print("Sending:", data_bytes)
req = urllib.request.Request('http://localhost:8000/api/products/search', data=data_bytes, headers={'Content-Type': 'application/json'})
try:
    resp = urllib.request.urlopen(req, timeout=5)
    print('Status:', resp.getcode())
    print(json.dumps(json.load(resp), indent=2))
except urllib.error.HTTPError as e:
    print('HTTP Error:', e.code, e.reason)
    print(e.read().decode())
except Exception as e:
    print('Error:', e)
