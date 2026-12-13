import pytest
from src.database import connect,create_schema,seed_database,run_join_queries

def setup_db(tmp_path,n=12):
    conn=connect(str(tmp_path/"test.db"))
    create_schema(conn)
    seed_database(conn,n)
    return conn

def test_seeded_record_count(tmp_path):
    conn=setup_db(tmp_path,20)
    assert conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]==20
    conn.close()

def test_inner_join_returns_matching_rows(tmp_path):
    conn=setup_db(tmp_path,12)
    frames=run_join_queries(conn)
    assert len(frames["inner_join"])==12
    conn.close()

def test_left_join_keeps_products_without_reviews(tmp_path):
    conn=setup_db(tmp_path,12)
    frames=run_join_queries(conn)
    assert len(frames["left_outer_join"])==12
    assert frames["left_outer_join"]["rating"].isna().sum()==3
    conn.close()

def test_category_outer_equivalent_keeps_all_categories(tmp_path):
    conn=setup_db(tmp_path,12)
    frames=run_join_queries(conn)
    assert len(frames["right_outer_join_equivalent"])>=6
    conn.close()

def test_invalid_record_count_rejected(tmp_path):
    conn=connect(str(tmp_path/"test.db"))
    create_schema(conn)
    with pytest.raises(ValueError,match="positive integer"):
        seed_database(conn,0)
    conn.close()

def test_foreign_key_constraint(tmp_path):
    conn=setup_db(tmp_path,3)
    with pytest.raises(Exception):
        conn.execute("INSERT INTO inventory VALUES (99,999,'Central',4)")
        conn.commit()
    conn.rollback()
    conn.close()

def test_nonnegative_price_constraint(tmp_path):
    conn=setup_db(tmp_path,3)
    with pytest.raises(Exception):
        conn.execute("INSERT INTO products VALUES (99,'Bad',1,-5)")
        conn.commit()
    conn.rollback()
    conn.close()

def test_indexes_created(tmp_path):
    conn=setup_db(tmp_path,3)
    names=[r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='index'")]
    assert "idx_products_category" in names
    conn.close()
