# 中国 5A 景区信息平台

大一下学期高级程序设计语言课程作业 Lab 4。网站用搜索、分布和推荐页面展示景区信息以及评分、评论和统计图表。

在仓库根目录启动静态服务器，然后打开 [搜索页](http://localhost:8000/testing.html)。

    python -m http.server 8000

[index.html](index.html) 展示景区分布。[web_for_scenic.html](web_for_scenic.html) 提供按城市和关键词推荐。页面读取 scenic_spots.xlsx，并通过 CDN 加载 SheetJS 和 ECharts，需要联网。

仓库也保留了数据准备文件。baidu_map_scraper.py 和 test.py 是当时使用的 Selenium 采集脚本，依赖 Chrome。data_cleaning.py 用 pandas 清洗 test1.db 中的景区记录，并写回该数据库。

## 项目文档

[页面与数据说明](docs/data-and-pages.md)
