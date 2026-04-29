import sqlite3
import os
from datetime import datetime

def upgrade_database(db_name="dry_cleaning.db"):
    if not os.path.exists(db_name):
        print(f"数据库 {db_name} 不存在，跳过升级。")
        return False
    
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    try:
        cursor.execute("PRAGMA table_info(members)")
        columns = [col[1] for col in cursor.fetchall()]
        
        print("正在检查并升级 members 表...")
        
        new_columns = [
            ("member_level", "TEXT DEFAULT '普通'"),
            ("address", "TEXT"),
            ("email", "TEXT"),
            ("id_card", "TEXT"),
            ("gender", "TEXT"),
            ("notes", "TEXT"),
            ("total_consume", "REAL DEFAULT 0.0"),
            ("last_transaction_date", "TEXT")
        ]
        
        for col_name, col_def in new_columns:
            if col_name not in columns:
                try:
                    cursor.execute(f"ALTER TABLE members ADD COLUMN {col_name} {col_def}")
                    print(f"  ✓ 添加列: {col_name}")
                except Exception as e:
                    print(f"  ✗ 添加列 {col_name} 失败: {e}")
            else:
                print(f"  - 列已存在: {col_name}")
        
        print("\n正在创建新表...")
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS member_level_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_name TEXT UNIQUE NOT NULL,
            level_code TEXT UNIQUE NOT NULL,
            min_consume REAL DEFAULT 0.0,
            discount_rate REAL DEFAULT 1.0,
            points_multiplier REAL DEFAULT 1.0,
            description TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        print("  ✓ member_level_config 表已创建/已存在")
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS operation_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operator TEXT,
            operation_type TEXT NOT NULL,
            target_table TEXT,
            target_id INTEGER,
            details TEXT,
            operation_date TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        print("  ✓ operation_logs 表已创建/已存在")
        
        print("\n正在初始化会员等级配置...")
        
        cursor.execute("SELECT COUNT(*) FROM member_level_config")
        if cursor.fetchone()[0] == 0:
            levels = [
                ("普通会员", "normal", 0.0, 1.0, 1.0, "基础会员，享受标准服务"),
                ("银卡会员", "silver", 500.0, 0.95, 1.2, "累计消费满500元升级，享受9.5折优惠"),
                ("金卡会员", "gold", 2000.0, 0.90, 1.5, "累计消费满2000元升级，享受9折优惠"),
                ("钻石会员", "diamond", 5000.0, 0.85, 2.0, "累计消费满5000元升级，享受8.5折优惠")
            ]
            
            cursor.executemany('''
            INSERT INTO member_level_config 
            (level_name, level_code, min_consume, discount_rate, points_multiplier, description)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', levels)
            print("  ✓ 会员等级配置已初始化")
        else:
            print("  - 会员等级配置已存在")
        
        print("\n正在更新现有会员的累计消费金额...")
        
        cursor.execute('''
        UPDATE members SET total_consume = (
            SELECT COALESCE(SUM(amount), 0) 
            FROM transactions 
            WHERE transactions.member_id = members.id 
            AND transactions.transaction_type = 'consume'
        )
        ''')
        print("  ✓ 累计消费金额已更新")
        
        cursor.execute('''
        UPDATE members SET last_transaction_date = (
            SELECT MAX(transaction_date) 
            FROM transactions 
            WHERE transactions.member_id = members.id
        )
        ''')
        print("  ✓ 最后交易日期已更新")
        
        print("\n正在自动升级会员等级...")
        
        cursor.execute('''
        UPDATE members SET member_level = (
            SELECT level_name FROM member_level_config 
            WHERE min_consume <= members.total_consume
            ORDER BY min_consume DESC
            LIMIT 1
        )
        ''')
        print("  ✓ 会员等级已自动升级")
        
        conn.commit()
        print("\n" + "=" * 50)
        print("数据库升级完成！")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"\n升级失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    upgrade_database()
