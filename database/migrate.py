import os
import sys
import argparse
from urllib.parse import urlparse
import psycopg2
from dotenv import load_dotenv

# Load env variables from root .env file
load_dotenv()

def run_migrations(password=None):
    supabase_url = os.getenv("SUPABASE_URL")
    if not supabase_url:
        print("Error: SUPABASE_URL is not set in environment variables.")
        sys.exit(1)

    parsed = urlparse(supabase_url)
    ref = parsed.netloc.split(".")[0]
    host = f"db.{ref}.supabase.co"
    user = "postgres"
    port = 5432
    dbname = "postgres"

    # Get password from arg, env, or prompt
    if not password:
        password = os.getenv("SUPABASE_DB_PASSWORD")
    
    if not password:
        if sys.stdin.isatty():
            import getpass
            print("SUPABASE_DB_PASSWORD not found in environment.")
            password = getpass.getpass("Enter your Supabase Database Password: ")
        else:
            print("Error: SUPABASE_DB_PASSWORD is not set and terminal is non-interactive.")
            print("Please add SUPABASE_DB_PASSWORD to your .env file or run with --password <pwd>")
            sys.exit(1)

    print(f"Connecting to database on {host}...")
    try:
        conn = psycopg2.connect(
            host=host,
            user=user,
            password=password,
            port=port,
            dbname=dbname,
            connect_timeout=10
        )
        conn.autocommit = True
        print("Connection successful! Running migrations...")
        
        # Read and run schema migration
        schema_path = os.path.join(os.path.dirname(__file__), "migrations", "01_init_schema.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            schema_sql = f.read()
            
        with conn.cursor() as cur:
            cur.execute(schema_sql)
            print("Schema migration completed successfully.")
            
        # Read and run seed migration
        seed_path = os.path.join(os.path.dirname(__file__), "migrations", "02_seed_data.sql")
        with open(seed_path, "r", encoding="utf-8") as f:
            seed_sql = f.read()
            
        with conn.cursor() as cur:
            cur.execute(seed_sql)
            print("Database seeding completed successfully.")

        # Verify tables exist
        print("\nVerifying database tables...")
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('topics', 'content_calendar', 'content_assets', 'performance_history');
            """)
            tables = [row[0] for row in cur.fetchall()]
            print(f"Active tables in public schema: {tables}")
            
            for t in ['topics', 'content_calendar', 'content_assets', 'performance_history']:
                if t in tables:
                    print(f"  [PASS] Table '{t}' exists.")
                else:
                    print(f"  [FAIL] Table '{t}' is missing!")
            
        # Verify read operations
        print("\nVerifying data reads...")
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM topics;")
            topics_count = cur.fetchone()[0]
            print(f"  Total topics in database: {topics_count}")
            
        conn.close()
        print("\nMigration process completed successfully!")
        
    except Exception as e:
        print(f"Error during migration execution: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Supabase DB Migration Runner")
    parser.add_argument("--password", help="Remote Postgres database password")
    args = parser.parse_args()
    
    run_migrations(args.password)
