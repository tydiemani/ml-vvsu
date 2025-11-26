import sqlite3
import json
import uuid
import os
from datetime import datetime, timezone

folder_path = r"C:\Users\тай дай хакер\Desktop\датасеты\parc"
json_file_path = os.path.join(folder_path, "articles_full_5501.json")

with open(json_file_path,'r', encoding='utf-8') as f:
    data = json.load(f)


db = sqlite3.connect("vvsu.db")
curs = db.cursor()

#curs.execute("""CREATE TABLE tru_hunna2 (
#    guid text,
#    title text,
#    description text,
#    url text,
#    published_at text,
#    comments_count text,
#    created_at_utc text,
#    rating text                                              
#) """)

for article in data['articles']:
    guid = str(uuid.uuid4())
    title = article['title']
    description = article['text']
    url = article['url']
    published_at = article['date']    
    comments_count = str(article['comments'])
    created_at_utc = datetime.now(timezone.utc).isoformat()  
    rating = str(article['rating'])


    curs.execute("""
        INSERT INTO tru_hunna2 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (guid, title, description, url, published_at, comments_count, created_at_utc, rating))


db.commit()
db.close()



