from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
import time
from bs4 import BeautifulSoup
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import requests
path=r"D:\git\Gitfile\members\第二周任务\msedgedriver.exe"
service=Service(path)
browser=webdriver.Edge(service=service)
url='https://www.shsongjiang.net/case/1001.html'
browser.get(url)
for i in range(50):
    button1 = WebDriverWait(browser, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='合同实拍']"))
    )
    browser.execute_script("arguments[0].scrollIntoView({block:'center'});", button1)
    try:
        button1.click()
    except Exception:
        browser.execute_script("arguments[0].click();", button1)
    time.sleep(2)
    content=browser.page_source
    soup=BeautifulSoup(content,'lxml')
    obj_list=soup.select("div.pro-item.entry-content[style*='display: block']")
    folder = r"D:\git\Gitfile\members\第二周任务\合同图片"
    for obj in obj_list:
        imgs = obj.select("p img")
        for j, img in enumerate(imgs):
            src = img.get("src")
            if not src:
                continue
            if src.startswith("//"):
                src = "https:" + src
            resp = requests.get(src, timeout=10)
            ext = src.split("?")[0].split(".")[-1]
            filename = f"{folder}\\{i}_{j}.{ext}"
            with open(filename, "wb") as f:
                f.write(resp.content)
    next=browser.find_element(By.CLASS_NAME,"nav-next")
    next.click()