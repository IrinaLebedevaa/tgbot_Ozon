import psycopg2

conn = psycopg2.connect(
    dbname="ozon",
    user="postgres",
    password="1256music",
    host="localhost",
    port="5432",
    options="-c client_encoding=UTF8"
)

cursor = conn.cursor()
cursor.execute("SELECT version();")
print(cursor.fetchone())
conn.close()
