from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from database.db_connection import Base

class SalesRecord(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    product_category = Column(String, index=True)
    product_name = Column(String)
    quantity = Column(Integer)
    price_per_unit = Column(Float)
    total_revenue = Column(Float)
    transaction_date = Column(DateTime(timezone=True), server_default=func.now())
    customer_id = Column(String)

class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_group = Column(String)
    acquisition_date = Column(DateTime(timezone=True), server_default=func.now())
    region = Column(String)
