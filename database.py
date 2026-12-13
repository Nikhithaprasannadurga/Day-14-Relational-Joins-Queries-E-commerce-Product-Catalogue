from __future__ import annotations
import json, sqlite3, time
from pathlib import Path
import pandas as pd

def connect(db_path: str) -> sqlite3.Connection:
    path=Path(db_path)
    path.parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS categories (
        category_id INTEGER PRIMARY KEY,
        category_name TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT NOT NULL,
        category_id INTEGER,
        price REAL NOT NULL CHECK(price >= 0),
        FOREIGN KEY(category_id) REFERENCES categories(category_id)
    );
    CREATE TABLE IF NOT EXISTS inventory (
        inventory_id INTEGER PRIMARY KEY,
        product_id INTEGER NOT NULL,
        warehouse TEXT NOT NULL,
        stock_quantity INTEGER NOT NULL CHECK(stock_quantity >= 0),
        FOREIGN KEY(product_id) REFERENCES products(product_id)
    );
    CREATE TABLE IF NOT EXISTS product_reviews (
        review_id INTEGER PRIMARY KEY,
        product_id INTEGER NOT NULL,
        rating REAL CHECK(rating >= 0 AND rating <= 5),
        FOREIGN KEY(product_id) REFERENCES products(product_id)
    );
    CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);
    CREATE INDEX IF NOT EXISTS idx_inventory_product ON inventory(product_id);
    CREATE INDEX IF NOT EXISTS idx_reviews_product ON product_reviews(product_id);
    """)
    conn.commit()

def seed_database(conn: sqlite3.Connection, record_count: int, random_seed: int=14) -> None:
    if not isinstance(record_count,int) or record_count < 1:
        raise ValueError("record_count must be a positive integer.")
    import random
    rng=random.Random(random_seed)
    categories=["Books","Electronics","Home","Fashion","Sports","Beauty"]
    conn.execute("DELETE FROM product_reviews")
    conn.execute("DELETE FROM inventory")
    conn.execute("DELETE FROM products")
    conn.execute("DELETE FROM categories")
    conn.executemany("INSERT INTO categories(category_id,category_name) VALUES (?,?)",
                     [(i+1,c) for i,c in enumerate(categories)])
    products=[]
    inventories=[]
    reviews=[]
    for pid in range(1,record_count+1):
        cat_id=((pid-1)%len(categories))+1
        products.append((pid,f"Product {pid:07d}",cat_id,round(rng.uniform(5,5000),2)))
        inventories.append((pid,pid,"Central",rng.randint(0,1000)))
        if pid%4 != 0: # deliberately leave some products without reviews
            reviews.append((pid,pid,round(rng.uniform(1,5),1)))
    conn.executemany("INSERT INTO products VALUES (?,?,?,?)",products)
    conn.executemany("INSERT INTO inventory VALUES (?,?,?,?)",inventories)
    conn.executemany("INSERT INTO product_reviews VALUES (?,?,?)",reviews)
    conn.commit()

def run_join_queries(conn: sqlite3.Connection) -> dict[str,pd.DataFrame]:
    queries={
      "inner_join": """
        SELECT p.product_id,p.product_name,c.category_name,p.price,
               i.warehouse,i.stock_quantity,r.rating
        FROM products p
        INNER JOIN categories c ON p.category_id=c.category_id
        INNER JOIN inventory i ON p.product_id=i.product_id
        LEFT JOIN product_reviews r ON p.product_id=r.product_id
        ORDER BY p.product_id
      """,
      "left_outer_join": """
        SELECT p.product_id,p.product_name,c.category_name,p.price,
               i.stock_quantity,r.rating
        FROM products p
        LEFT OUTER JOIN categories c ON p.category_id=c.category_id
        LEFT OUTER JOIN inventory i ON p.product_id=i.product_id
        LEFT OUTER JOIN product_reviews r ON p.product_id=r.product_id
        ORDER BY p.product_id
      """,
      "right_outer_join_equivalent": """
        SELECT c.category_id,c.category_name,p.product_id,p.product_name,p.price
        FROM categories c
        LEFT JOIN products p ON p.category_id=c.category_id
        ORDER BY c.category_id,p.product_id
      """
    }
    return {name:pd.read_sql_query(sql,conn) for name,sql in queries.items()}

def run_pipeline(settings: dict) -> dict:
    started=time.perf_counter()
    db_path=settings["database_path"]
    count=settings["record_count"]
    conn=connect(db_path)
    try:
        create_schema(conn)
        seed_database(conn,count,settings.get("random_seed",14))
        query_start=time.perf_counter()
        frames=run_join_queries(conn)
        query_seconds=time.perf_counter()-query_start
        out=Path(settings["output_dir"]); out.mkdir(parents=True,exist_ok=True)
        for name,df in frames.items():
            df.to_csv(out/f"{name}.csv",index=False)
        explain=pd.read_sql_query(
            "EXPLAIN QUERY PLAN SELECT p.product_id,c.category_name FROM products p "
            "JOIN categories c ON p.category_id=c.category_id",conn)
        explain.to_csv(out/"query_plan.csv",index=False)
        elapsed=time.perf_counter()-started
        metrics={
          "records_seeded":count,
          "inner_join_rows":len(frames["inner_join"]),
          "left_outer_join_rows":len(frames["left_outer_join"]),
          "right_outer_join_equivalent_rows":len(frames["right_outer_join_equivalent"]),
          "build_query_export_seconds":round(elapsed,6),
          "join_query_seconds":round(query_seconds,6),
          "records_per_second":round(count/elapsed,2) if elapsed else None,
          "database_engine":"SQLite"
        }
        (out/"benchmark.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
        return metrics
    finally:
        conn.close()
