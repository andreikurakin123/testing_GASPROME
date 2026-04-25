import psycopg2

DB_CONFIG = {
    'dbname': '',
    'user': '',
    'password': '',
    'host': 'localhost', #или элефент
    'port': ''
}

def load_dds():
    print("ELT 2: Трансформация данных из STG в DDS")
    
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    sql_transformations = [
        
        """
        INSERT INTO dds.hub_user (hub_user_hk, user_id, load_dt, record_source)
        SELECT DISTINCT
            md5(user_id::text) AS hub_user_hk,
            user_id,
            load_dt,
            'jsonplaceholder' AS record_source
        FROM stg.posts
        ON CONFLICT (hub_user_hk) DO NOTHING; -- Игнорируем дубликаты
        """,
        
        """
        INSERT INTO dds.hub_post (hub_post_hk, post_id, load_dt, record_source)
        SELECT DISTINCT
            md5(post_id::text) AS hub_post_hk,
            post_id,
            load_dt,
            'jsonplaceholder' AS record_source
        FROM stg.posts
        ON CONFLICT (hub_post_hk) DO NOTHING;
        """,
        
        """
        INSERT INTO dds.link_user_post (link_user_post_hk, hub_user_hk, hub_post_hk, load_dt, record_source)
        SELECT DISTINCT
            md5(user_id::text || post_id::text) AS link_user_post_hk,
            md5(user_id::text) AS hub_user_hk,
            md5(post_id::text) AS hub_post_hk,
            load_dt,
            'jsonplaceholder' AS record_source
        FROM stg.posts
        ON CONFLICT (link_user_post_hk) DO NOTHING;
        """,
        
        # В Сателлитах мы проверяем hash_diff. Если данные не изменились, новая запись не вставляется.
        """
        INSERT INTO dds.sat_post (hub_post_hk, hash_diff, title, body, load_dt, record_source)
        SELECT 
            md5(post_id::text) AS hub_post_hk,
            md5(COALESCE(title, '') || COALESCE(body, '')) AS hash_diff,
            title,
            body,
            load_dt,
            'jsonplaceholder' AS record_source
        FROM stg.posts s
        WHERE NOT EXISTS (
            -- Проверяем, есть ли уже такая же актуальная запись по хешу атрибутов
            SELECT 1 
            FROM dds.sat_post sat 
            WHERE sat.hub_post_hk = md5(s.post_id::text)
              AND sat.hash_diff = md5(COALESCE(s.title, '') || COALESCE(s.body, ''))
        );
        """
    ]
    
    try:
        for query in sql_transformations:
            cursor.execute(query)
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        print(f"Ошибка при трансформации: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    load_dds()