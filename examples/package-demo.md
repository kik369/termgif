# Package Demo
$ pip install requests
> Collecting requests
>   Downloading requests-2.31.0-py3-none-any.whl (62 kB)
> Installing collected packages: requests
> Successfully installed requests-2.31.0
---
$ python -c "import requests; print(requests.__version__)"
> 2.31.0
---
$ cat > hello.py << 'EOF'
> import requests
> r = requests.get("https://httpbin.org/get")
> print(f"Status: {r.status_code}")
> EOF
---
$ python hello.py
> Status: 200
> 🎉 All done!
---
@delay 300
$ # termgif makes it easy to demo your CLI tools
$ termgif package-demo.md -o demo.gif --fg '#00FF00' --bg '#0D0208'
> ✅ Rendered 5 frame(s)
> 🎬 GIF assembled: demo.gif