import requests

r = requests.post("http://127.0.0.1:8000/chat", json={
    "message": "What is FastAPI?",
    "system": "You are a helpful assistant. Be brief."
})
print(r.json())