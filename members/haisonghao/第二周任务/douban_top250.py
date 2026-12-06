import requests
from bs4 import BeautifulSoup
import time
import re
import csv
headers = {
    "User-Agent":"Mozilla/5.0(Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36"
}
all_movies = []
for start in range(0, 250, 25):
    url = f"https://movie.douban.com/top250?start={start}"
    response = requests.get(url, headers=headers, verify=False, proxies={"http": None, "https": None})
    soup = BeautifulSoup(response.text,"html.parser")
    items = soup.find_all("div",class_="item")
    for item in items:
        name = item.find("span",class_="title").text
        rating = item.find("span",class_="rating_num").text
        bd = item.find("div",class_="bd").get_text(" ",strip = True)
        director = bd.split("导演: ")[1].split("主演")[0].strip()
        year = re.search(r"(\d{4})", bd).group()
        all_movies.append([name, rating,director,year ])
    print(f"start={start} 拿到 {len(items)} 个")
    time.sleep(2)

print("总数:", len(all_movies))
for i ,name in enumerate(all_movies[:10], 1):
    print(i,name[0], name[1])
with open("douban250.csv", "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["排名", "片名", "评分", "导演", "年份"])   # 写表头
    for i, movie in enumerate(all_movies, 1):
        writer.writerow([i] + movie)                           # 写 250 行数据


