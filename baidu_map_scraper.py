from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import sqlite3
import time

# 连接SQLite数据库
db_path = 'test.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 初始化Selenium WebDriver
driver = webdriver.Chrome()  # 确保你已经安装了ChromeDriver
base_url = "https://map.baidu.com/@13034608,4372134,13z"
driver.get(base_url)
time.sleep(3)  # 等待页面加载完成

# 获取数据库中的景点名称
cursor.execute('SELECT id, name FROM scenic_spots')
spots = cursor.fetchall()

# 遍历每个景点并在百度地图中搜索
for spot_id, spot_name in spots:
    try:
        # 输入景点名称
        search_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "sole-input"))
        )
        search_input.clear()
        search_input.send_keys(spot_name)

        # 点击搜索按钮
        search_button = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "search-button"))
        )
        search_button.click()
        time.sleep(3)  # 等待搜索结果加载完成

        # 提取位置信息
        address_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.cf.mb_5 div.row.addr span.n-grey"))
        )
        full_address = address_element.get_attribute('title')

        # 提取省市信息
        if '市' in full_address:
            location = full_address.split('市')[0] + '市'
        else:
            location = full_address

        # 更新数据库中的位置信息
        cursor.execute('''
            UPDATE scenic_spots
            SET location = ?
            WHERE id = ?
        ''', (location, spot_id))
        conn.commit()

        print(f"Updated {spot_name} with location {location}")

    except Exception as e:
        print(f"Failed to process {spot_name}: {e}")

# 关闭WebDriver和数据库连接
driver.quit()
conn.close()
