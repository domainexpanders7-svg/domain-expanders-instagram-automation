import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

host = "db.kozyoenlpookqucqzwjh.supabase.co"
user = "postgres"
port = 5432
dbname = "postgres"

service_role = os.getenv("Supabase_Service_Role_Key") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
anon_key = os.getenv("SUPABASE_ANON_KEY")

passwords = [
    "kozyoenlpookqucqzwjh",
    "postgres",
    "admin",
    "supabase",
    # Try the keys themselves
    service_role,
    anon_key
]

for pwd in passwords:
    if not pwd:
        continue
    display_pwd = pwd[:10] + "..." if len(pwd) > 10 else pwd
    print(f"Trying password: {display_pwd}")
    try:
        conn = psycopg2.connect(
            host=host,
            user=user,
            password=pwd,
            port=port,
            dbname=dbname,
            connect_timeout=5
        )
        print("  Connection SUCCESS!")
        conn.close()
        break
    except Exception as e:
        print(f"  Connection failed: {e}")
