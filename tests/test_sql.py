import pytest
from database.query_engine import SafeQueryEngine

def test_safe_query_engine_blocks_writes():
    engine = SafeQueryEngine()
    
    # Test malicious write
    df, error = engine.execute_query("DROP TABLE users;")
    assert df is None
    assert "Security constraint" in error
    
    df, error = engine.execute_query("UPDATE users SET admin=1;")
    assert df is None
    assert "Security constraint" in error

def test_safe_query_engine_allows_reads():
    engine = SafeQueryEngine()
    
    # We don't have initialized table data in the test runner out of the box,
    # so we test a basic sqlite dual equivalent.
    df, error = engine.execute_query("SELECT 1 as test_col;")
    assert error is None
    assert "test_col" in df.columns
    assert df.iloc[0]["test_col"] == 1
