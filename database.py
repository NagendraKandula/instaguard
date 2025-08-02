import psycopg2
import os
from dotenv import load_dotenv
load_dotenv()

conn = psycopg2.connect(
    dbname=os.getenv('PG_DB'),
    user=os.getenv('PG_USER'),
    password=os.getenv('PG_PASS'),
    host=os.getenv('PG_HOST'),
    port=os.getenv('PG_PORT')
)
conn.autocommit = True

with conn.cursor() as c:
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        instagram_user_id TEXT UNIQUE,
        access_token TEXT
    )''')

def save_user_token(instagram_user_id, access_token):
    with conn.cursor() as c:
        c.execute('''INSERT INTO users (instagram_user_id, access_token)
                     VALUES (%s, %s)
                     ON CONFLICT (instagram_user_id) DO UPDATE
                     SET access_token = EXCLUDED.access_token''',
                  (instagram_user_id, access_token))


def get_all_users():
    with conn.cursor() as c:
        c.execute('SELECT instagram_user_id, access_token FROM users')
        return c.fetchall()
