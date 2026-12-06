import sqlite3
import pandas as pd

# 连接数据库
db_path = 'test1.db'
conn = sqlite3.connect(db_path)

# 读取数据
df = pd.read_sql_query('SELECT * FROM scenic_spots', conn)

# 删除 location 为 null 的行
df = df[df['location'].notna()]

# 清洗 location 列
def clean_location(location):
    # 处理不以 "市" 结尾的情况
    if not location.endswith('市'):
        if '州' in location:
            location = location.split('州')[0] + '州'
        elif '省' in location:
            location = location.split('省')[0] + '省'
    
    # 处理包含两个 "市" 的情况
    if location.count('市') > 1:
        location = location.split('市')[0] + '市'
    
    return location

df['location'] = df['location'].apply(clean_location)

# 添加 province 列
def extract_province(location):
    if '省' in location:
        return location.split('省')[0] + '省'
    elif '自治区' in location:
        return location.split('自治区')[0] + '自治区'
    elif any(city in location for city in ['北京', '上海', '天津', '重庆']):
        for city in ['北京', '上海', '天津', '重庆']:
            if city in location:
                return city
    else:
        return None

df['province'] = df['location'].apply(extract_province)

# 删除 province 列中 "自治区" 后的内容
df['province'] = df['province'].apply(lambda x: x.split('自治区')[0] + '自治区' if x and '自治区' in x else x)

# 确保数据库表中不存在重复的 province 列
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(scenic_spots)')
columns = [info[1] for info in cursor.fetchall()]

if 'province' not in columns:
    cursor.execute('ALTER TABLE scenic_spots ADD COLUMN province TEXT')
    conn.commit()

# 将清洗后的数据写回数据库之前，重新排列 id 列
df.reset_index(drop=True, inplace=True)
df['id'] = df.index + 1

# 将清洗后的数据写回数据库
df.to_sql('scenic_spots', conn, if_exists='replace', index=False)

# 关闭数据库连接
conn.close()

print("数据清洗和分析完成")
