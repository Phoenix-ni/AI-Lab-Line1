import requests
from bs4 import BeautifulSoup
import time
import csv
headers={
    'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36 Edg/158.0.0'
}
with open(r"D:\git\Gitfile\members\第二周任务\douban.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["电影名","评分"])
    for start in range(0,250,25):
        url=f"https://movie.douban.com/top250?start={start}"
        response=requests.get(url=url,headers=headers)
        content=response.text
        soup=BeautifulSoup(content,'lxml')
        obj_list=soup.select('.item')
        for obj in obj_list:
            title=obj.select_one('.info .hd span.title').get_text(strip=True)
            score=obj.select_one('.info .bd .rating_num').get_text(strip=True)
            people=obj.select_one('.info')
            w.writerow([title,score])
        time.sleep(1)