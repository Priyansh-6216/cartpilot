import urllib.request, json
data = json.dumps({"product_name": "Tito's Vodka", "quantity": 1}).encode()
req = urllib.request.Request('http://localhost:8000/api/products/search', data=data, headers={'Content-Type': 'application/json'})
try:
    resp = urllib.request.urlopen(req, timeout=5)
    print('Status:', resp.getcode())
    print(json.dumps(json.load(resp), indent=2))
except Exception as e:
    print('Error:', e)
