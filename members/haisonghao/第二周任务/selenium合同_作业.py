import os
import socket
import time
import requests



_orig_getaddrinfo = socket.getaddrinfo


def _fixed_getaddrinfo(host, port, *args, **kwargs):
    if host == "localhost":
        host = "127.0.0.1"
    return _orig_getaddrinfo(host, port, *args, **kwargs)


socket.getaddrinfo = _fixed_getaddrinfo
print("已强制 localhost -> 127.0.0.1")

for key in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy",
            "ALL_PROXY", "all_proxy"]:
    os.environ.pop(key, None)
os.environ["NO_PROXY"] = "*"
os.environ["no_proxy"] = "*"

from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By

service = Service(
    executable_path=r"C:\Users\33243\.cache\selenium\msedgedriver\win64\132.0.2957.178\msedgedriver.exe"
)

driver = webdriver.Edge(service=service)
driver.get("https://www.shsongjiang.net/case/1001.html")
print("标题是:",driver.title)
cons = driver.find_elements(By.CSS_SELECTOR, "div.pro-item img")
print("正文图片数量:", len(cons))
if cons:
    print("第一张图片 src:", cons[0].get_attribute("src"))
os.makedirs("合同图片", exist_ok=True)
for page in range(50):
    cons = driver.find_elements(By.CSS_SELECTOR, "div.pro-item img")
    for i, img in enumerate(cons):
        src = img.get_attribute("src")          # 取出图片地址
        if src.startswith("/"):                 # 如果是第③种"半截路径"
            src = "https://www.shsongjiang.net" + src   # 补成完整网址
        data = requests.get(src).content        # 下载图片的二进制内容
        name = f"合同图片/第{page+1}页_第{i+1}张.jpg"   # 起文件名
        with open(name, "wb") as f:             # wb = 以二进制方式写入文件
            f.write(data)
    print(f"第 {page+1} 页完成，下载 {len(cons)} 张")
    driver.find_element(By.CSS_SELECTOR, "div.nav-next a").click()
    time.sleep(1)
driver.quit()
