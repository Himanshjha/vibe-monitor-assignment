import time, requests, random

URL = "http://localhost:8000/hello"

def main():
    for i in range(150):
        try:
            r = requests.get(URL, timeout=3)
            print(i, r.status_code, r.text)
        except Exception as e:
            print(i, "ERR", e)
        time.sleep(random.uniform(0.05, 0.2))

if __name__ == "__main__":
    main()
