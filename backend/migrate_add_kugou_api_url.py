import sqlite3
import os
from extensions import db
from app import create_app

def migrate_database():
    app = create_app()
    
    with app.app_context():
        db_path = app.config.get('SQLALCHEMY_DATABASE_URI', '').replace('sqlite:///', '')
        if db_path:
            db_path = os.path.join(app.root_path, db_path) if not os.path.isabs(db_path) else db_path
            
            if os.path.exists(db_path):
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                
                try:
                    cursor.execute("PRAGMA table_info(user)")
                    columns = [col[1] for col in cursor.fetchall()]
                    
                    if 'kugou_api_url' not in columns:
                        print("Adding kugou_api_url column to user table...")
                        cursor.execute("ALTER TABLE user ADD COLUMN kugou_api_url VARCHAR(512)")
                        conn.commit()
                        print("Migration completed successfully!")
                    else:
                        print("kugou_api_url column already exists.")
                        
                except Exception as e:
                    print(f"Error during migration: {e}")
                finally:
                    conn.close()
            else:
                print(f"Database file not found: {db_path}")
        else:
            print("No database URI configured.")

if __name__ == '__main__':
    migrate_database()
