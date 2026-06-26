from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

# Database Models
class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    enabled = Column(Boolean, default=True)
    base_url = Column(String(200), nullable=False)
    login_url = Column(String(200))
    config = Column(Text)  # JSON configuration for selectors, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    product_mappings = relationship("ProductMapping", back_populates="supplier")
    search_results = relationship("SearchResult", back_populates="supplier")

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    brand = Column(String(100))
    size = Column(String(50))  # e.g., "750ml", "1L"
    category = Column(String(100))  # e.g., "Vodka", "Whiskey"
    sku = Column(String(100))  # Universal SKU if available
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    mappings = relationship("ProductMapping", back_populates="product")
    search_results = relationship("SearchResult", foreign_keys="[SearchResult.product_id]", back_populates="product")

class ProductMapping(Base):
    __tablename__ = "product_mappings"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    supplier_product_code = Column(String(100))  # Supplier-specific product code
    supplier_name_variant = Column(String(200))  # How supplier names this product
    confidence_score = Column(Integer, default=100)  # Match confidence (0-100)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    product = relationship("Product", back_populates="mappings")
    supplier = relationship("Supplier", back_populates="product_mappings")

class SearchResult(Base):
    __tablename__ = "search_results"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    search_query = Column(String(200), nullable=False)
    found = Column(Boolean, default=False)
    matched_product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    price = Column(String(50))  # Stored as string to handle various formats
    availability = Column(String(100))  # e.g., "In Stock", "Out of Stock"
    url = Column(String(500))  # Product URL on supplier site
    confidence_score = Column(Integer, default=0)  # Match confidence for this search
    searched_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    product = relationship("Product", foreign_keys=[product_id], back_populates="search_results")
    supplier = relationship("Supplier", back_populates="search_results")
    matched_product = relationship("Product", foreign_keys=[matched_product_id])

class OrderHistory(Base):
    __tablename__ = "order_history"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(200), nullable=False)
    quantity = Column(Integer, nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    status = Column(String(50))  # e.g., "success", "failed", "partial"
    message = Column(Text)
    ordered_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    supplier = relationship("Supplier")