# 第二周任务：HTTP + 爬虫与数据采集 + 网络解析

> 作者：海嵩皓　｜　技术栈：requests + BeautifulSoup + Selenium + Pandas　｜　环境：Python 3.10 (py310)

## 考核要求完成情况

| 要求 | 实现 |
|---|---|
| 基础 1：requests + BeautifulSoup 爬豆瓣 Top250 | `douban_top250.py`，爬取 250 部电影名称 |
| 进阶 1：额外爬评分/导演/年份，存 CSV | `douban250.csv`（250 条，5 列：排名/片名/评分/导演/年份） |
| 基础 2：Selenium 爬合同图片（点击翻页） | `selenium合同_作业.py`，定位 `div.pro-item img`、点击"下一篇"、下载图片 |
| 基础 3：网络解析笔记 | `网络解析笔记.md`（含 `ipconfig`、`arp -a` 真实实验截图） |
| 交付物 3：爬取思路 + 遇到的问题 | 见下方两节 |

> 说明：合同图片爬虫的代码逻辑（翻页 + 下载 + 补 URL）已跑通验证，但因部分图片链接失效 + 偶发网络超时，未跑到完整的 50 页数据量，此处只提交代码。

## 爬虫思路

### 豆瓣 Top250（requests + BeautifulSoup，静态网页）

1. 翻页：`for start in range(0, 250, 25)`，拼出 10 个页面 URL。
2. 解析：每页 `find_all("div", class_="item")`，从每个条目里取片名、评分、导演、年份。
3. 存储：用 `csv.writer` 写入 `douban250.csv`，编码用 `utf-8-sig`（Excel 打开中文不乱码）。

### 合同图片（Selenium，动态网页）

1. 打开起始页，用 `find_elements(By.CSS_SELECTOR, "div.pro-item img")` 定位正文里的合同扫描件。
2. 遍历图片取 `src`，遇到以 `/` 开头的"半截路径"就补上域名 `https://www.shsongjiang.net`。
3. 用 `requests.get(src).content` 下载二进制图片，以 `wb` 模式写入本地文件。
4. 点击 `div.nav-next a` 翻到下一页，`time.sleep(1)` 等加载，循环处理。

## 遇到的问题

1. **SSL 证书报错** —— 部分站点证书校验失败，加 `verify=False` 解决。
2. **本机代理劫持** —— 环境里有代理把请求转发到 `127.0.0.1:xxxx`，用 `proxies={"http": None, "https": None}` 绕开。
3. **Selenium 连不上驱动** —— 报 `Can not connect to the Service`。排查发现是 Steam++（Watt Toolkit）加速器的后台进程劫持了本机 `127.0.0.1` 回环连接，导致 Selenium 连不上驱动端口。关掉该软件后恢复。驱动版本与 Edge 浏览器需保持主版本一致（均为 132）。
4. **图片链接失效 / 偶发超时** —— 部分合同图片 URL 返回 404，或下载时偶发连接超时，会让整个脚本中断。可用 `try/except` + `timeout=10` + 检查 `status_code == 200` 做容错。
5. **中文乱码** —— matplotlib 图表和 CSV 都要显式指定中文字体 / `utf-8-sig` 编码。

## 运行

```bash
pip install requests beautifulsoup4 lxml
python douban_top250.py
# 合同爬虫需先安装匹配版本的 msedgedriver，再运行：
python selenium合同_作业.py
```

## 文件说明

- `douban_top250.py` —— 豆瓣爬虫源码
- `douban250.csv` —— 爬取结果（250 条）
- `selenium合同_作业.py` —— 合同图片爬虫源码
- `网络解析笔记.md` —— 网络解析学习笔记
- `实验截图/` —— `ipconfig`、`arp -a` 的真实输出截图
