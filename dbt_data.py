import requests
import duckdb
import pandas as pd
 
### Extract data from api
url_product = 'https://api.escuelajs.co/api/v1/products'
 
res = requests.get(url_product)
 
if res.status_code != 200 :
    raise ValueError('Cannot reach API ')
   
 
# print(res.json()[0])
data = res.json()
 
ids, titles, prices, category_id = [], [], [], []
for i in data :
    ids.append(i['id'])
    titles.append(i['title'])
    prices.append(i['price'])
    category_id.append(i['category']['id'])
 
df = pd.DataFrame({'product_id':ids, 'product_title':titles,
                   'product_price':prices, 'category_id':category_id})
 
 
### Load data to datawarehouse
 
conn = duckdb.connect('dev.duckdb')
 
conn.register('user_df', df)
 
conn.execute('CREATE TABLE users AS SELECT * FROM user_df')
 
conn.close()

