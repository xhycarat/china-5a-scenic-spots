import pandas as pd

# 读取Excel文件
df = pd.read_excel('scenic_spots.xlsx')

# 将数据转换为JSON格式
data = df.to_json(orient='records')

# 将JSON数据保存到文件
with open('data.json', 'w') as f:
    f.write(data)
