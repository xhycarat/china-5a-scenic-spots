# 页面与数据说明

网站启动后由浏览器直接读取 [scenic_spots.xlsx](../scenic_spots.xlsx)。工作簿的 `scenic_spots` 工作表有 426 条数据，另有一行表头。首屏和页面导航都可以从本地静态服务器访问。

## 访问顺序

| 页面 | 入口和用途 |
| --- | --- |
| [testing.html](../testing.html) | 从搜索页开始，按名称或地区找景区 |
| [index.html](../index.html) | 浏览分布图和各省统计，查看景区详情 |
| [web_for_scenic.html](../web_for_scenic.html) | 结合城市与关键词看推荐结果 |

浏览器使用 SheetJS 解析工作簿，并使用 ECharts 绘制图表。从仓库根目录运行 `python -m http.server 8000` 后访问 `http://localhost:8000/testing.html`。外部脚本和地图资源需要联网。

## 数据文件和脚本

课程报告记录的数据准备顺序是采集数据写入 SQLite、清洗数据、导出 CSV，再转成网页使用的 Excel 工作簿。查看页面可以直接使用仓库里的工作簿。

| 文件 | 内容或作用 |
| --- | --- |
| [scenic_spots.xlsx](../scenic_spots.xlsx) | 页面实际读取的数据，含景区名称、所在地、来源链接、评分、评论计数、标签和省份 |
| [test1.db](../test1.db) | 清洗流程使用的 SQLite 数据，`scenic_spots` 表有 426 条记录 |
| [scenic_spots.db](../scenic_spots.db) | 300 条记录的另一份数据快照，含地址、电话、热度和评价等字段 |
| [test.py](../test.py) | 课程中用于采集携程景区数据的 Selenium 脚本，启动时会重建当前目录的 `test.db` |
| [baidu_map_scraper.py](../baidu_map_scraper.py) | 百度地图补充查询实验，读取当前目录的 `test.db` |
| [data_cleaning.py](../data_cleaning.py) | 使用 pandas 整理城市和省份，将结果写回 `test1.db` |
| [changeToJson.py](../changeToJson.py) | 将工作簿导出为 `data.json`，运行需要 pandas 和 Excel 读取依赖 |

这些数据反映课程项目采集和整理时的快照。运行采集或清洗脚本前可把相应数据库复制到单独的目录。
