from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import sqlite3
import time
import os

# 删除现有的数据库文件
db_path = 'test.db'
if os.path.exists(db_path):
    os.remove(db_path)

# 重新创建并连接SQLite数据库
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 创建数据库表
cursor.execute('''
    CREATE TABLE scenic_spots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        location TEXT,
        url TEXT,
        total_reviews INTEGER,
        average_score REAL,
        positive_reviews INTEGER,
        negative_reviews INTEGER
    )
''')
conn.commit()

# 设置Selenium WebDriver
driver = webdriver.Chrome()  
base_url = "https://you.ctrip.com/sight/china110000.html"

# 访问指定URL
driver.get(base_url)
time.sleep(3)  # 等待页面加载完成

try:
    # 勾选 "只看中国" 选项
    china_only_checkbox = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//div[contains(text(), '只看中国')]"))
    )
    china_only_checkbox.click()
    time.sleep(1)

    # 勾选 "5A" 选项
    five_a_checkbox = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//div[contains(text(), '5A')]"))
    )
    five_a_checkbox.click()
    time.sleep(1)

    # 定义一个函数来提取当前页面的景点信息
    def extract_spots():
        spots = driver.find_elements(By.CSS_SELECTOR, "div._3_bifVPw2i7_y1uv7g1RUj a")
        for spot in spots:
            name = spot.text
            url = spot.get_attribute("href")
            try:
                location_element = spot.find_element(By.XPATH, ".//span[@class='_3CIR0seeyY8j14XCMZj1jz']")
                location = location_element.text
                if '·' in location:
                    location = location.split('·')[0].strip()
            except Exception as e:
                print(f"Failed to retrieve location for {name}: {e}")
                location = None
            cursor.execute('''
                INSERT INTO scenic_spots (name, location, url) VALUES (?, ?, ?)
            ''', (name, location, url))
        conn.commit()

    # 提取第一页的景点信息
    extract_spots()

    # 遍历所有页码，最多45页
    max_pages = 45
    current_page = 1

    while current_page < max_pages:
        try:
            # 查找并点击“下一页”按钮
            next_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "li.ant-pagination-next a"))
            )
            next_button.click()
            time.sleep(3)  # 等待页面加载完成

            # 提取当前页的景点信息
            extract_spots()
            current_page += 1
        except Exception as e:
            print("已到达最后一页或出现错误:", e)
            break

except Exception as e:
    print(f"Failed to retrieve data: {e}")

# 扩充景点详细信息
def extract_detail_info(spot_url):
    driver.get(spot_url)
    time.sleep(2)  # 等待页面加载

    total_reviews, average_score, positive_reviews, negative_reviews, tags = None, None, None, None, []

    try:
        total_reviews_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'moduleTitle') and contains(text(), '用户点评')]"))
        )
        total_reviews = int(total_reviews_element.text.split('(')[1].split(')')[0])
    except Exception as e:
        print(f"Failed to retrieve total reviews for {spot_url}: {e}")

    try:
        average_score_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.averageScoreBox span.averageScore"))
        )
        average_score = float(average_score_element.text)
    except Exception as e:
        print(f"Failed to retrieve average score for {spot_url}: {e}")

    try:
        positive_reviews_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'hotTag') and contains(text(), '好评')]"))
        )
        positive_reviews = int(positive_reviews_element.text.split('(')[1].split(')')[0])
    except Exception as e:
        print(f"Failed to retrieve positive reviews for {spot_url}: {e}")

    try:
        negative_reviews_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[contains(@class, 'hotTag') and contains(text(), '差评')]"))
        )
        negative_reviews = int(negative_reviews_element.text.split('(')[1].split(')')[0])
    except Exception as e:
        print(f"Failed to retrieve negative reviews for {spot_url}: {e}")

    try:
        tag_elements = driver.find_elements(By.XPATH, "//div[@class='hotTags']//span[@class='hotTag']")
        for tag in tag_elements:
            tags.append(tag.text)
    except Exception as e:
        print(f"Failed to retrieve tags for {spot_url}: {e}")

    return total_reviews, average_score, positive_reviews, negative_reviews, tags

# 更新数据库中的景点详细信息
def update_spots_with_details():
    cursor.execute('SELECT id, url FROM scenic_spots')
    spots = cursor.fetchall()

    for spot_id, spot_url in spots:
        total_reviews, average_score, positive_reviews, negative_reviews, tags = extract_detail_info(spot_url)
        cursor.execute('''
            UPDATE scenic_spots 
            SET total_reviews = ?, average_score = ?, positive_reviews = ?, negative_reviews = ?
            WHERE id = ?
        ''', (total_reviews, average_score, positive_reviews, negative_reviews, spot_id))
        conn.commit()

        for i, tag in enumerate(tags):
            tag_column = f'tag_{i+1}'
            try:
                cursor.execute(f'ALTER TABLE scenic_spots ADD COLUMN {tag_column} TEXT')
            except sqlite3.OperationalError:
                # Column already exists
                pass
            cursor.execute(f'UPDATE scenic_spots SET {tag_column} = ? WHERE id = ?', (tag, spot_id))
        conn.commit()

# 调用函数更新详细信息
update_spots_with_details()

# 关闭WebDriver和数据库连接
driver.quit()
conn.close()
