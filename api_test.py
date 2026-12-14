import requests

url = "https://jsonplaceholder.typicode.com/posts/1"

response = requests.get(url)

if response.status_code == 200:

    data = response.json()

    print("API Connection Successful")

    print("Title:", data["title"])

    print("Body:", data["body"])

else:
    print("API Connection Failed")