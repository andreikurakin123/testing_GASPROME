import requests
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime

DB_CONFIG = {
    'dbname': '',
    'user': '',
    'password': '',
    'host': 'localhost', #или элефент
    'port': ''
}

URL = "https://jsonplaceholder.typicode.com/posts/"

def load_stg():
    print("ELT 1: Загрузка данных")
    
    response = requests.get(URL)
    response.raise_for_status()
    data = response.json()
    
    load_dt = datetime.now()
    records = []
    for item in data:
        records.append((
            item.get('userId'),
            item.get('id'),
            item.get('title'),
            item.get('body'),
            load_dt
        ))
        
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        cursor.execute("TRUNCATE TABLE stg.posts;")
        
        insert_query = """
            INSERT INTO stg.posts (user_id, post_id, title, body, load_dt)
            VALUES %s
        """
        execute_values(cursor, insert_query, records)
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        print(f"Ошибка при загрузке: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    load_stg()