from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.database.models import Supplier
from app.suppliers.service import supplier_service
from app.suppliers.base_adapter import SupplierConfig
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/", response_model=list[dict])
async def get_suppliers(db: Session = Depends(get_db)):
    """Get all suppliers"""
    suppliers = db.query(Supplier).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "display_name": s.display_name,
            "base_url": s.base_url,
            "login_url": s.login_url,
            "enabled": s.enabled,
            "created_at": s.created_at.isoformat() if s.created_at else None,
            "updated_at": s.updated_at.isoformat() if s.updated_at else None
        }
        for s in suppliers
    ]

@router.post("/")
async def create_supplier(
    name: str,
    display_name: str,
    base_url: str,
    login_url: str = None,
    config: dict = None,
    db: Session = Depends(get_db)
):
    """Create a new supplier"""
    # Check if supplier already exists
    existing = db.query(Supplier).filter(Supplier.name == name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Supplier with this name already exists")

    supplier = Supplier(
        name=name,
        display_name=display_name,
        base_url=base_url,
        login_url=login_url or base_url,
        config=config or {}
    )
    db.add(supplier)
    db.commit()
    db.refresh(supplier)

    return {
        "id": supplier.id,
        "name": supplier.name,
        "display_name": supplier.display_name,
        "message": "Supplier created successfully"
    }

@router.put("/{supplier_id}")
async def update_supplier(
    supplier_id: int,
    display_name: str = None,
    base_url: str = None,
    login_url: str = None,
    enabled: bool = None,
    config: dict = None,
    db: Session = Depends(get_db)
):
    """Update an existing supplier"""
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    if display_name is not None:
        supplier.display_name = display_name
    if base_url is not None:
        supplier.base_url = base_url
    if login_url is not None:
        supplier.login_url = login_url
    if enabled is not None:
        supplier.enabled = enabled
    if config is not None:
        supplier.config = config

    db.commit()
    db.refresh(supplier)

    return {
        "id": supplier.id,
        "name": supplier.name,
        "display_name": supplier.display_name,
        "message": "Supplier updated successfully"
    }

@router.delete("/{supplier_id}")
async def delete_supplier(supplier_id: int, db: Session = Depends(get_db)):
    """Delete a supplier"""
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    db.delete(supplier)
    db.commit()

    return {"message": "Supplier deleted successfully"}

@router.post("/{supplier_id}/test-connection")
async def test_supplier_connection(
    supplier_id: int,
    username: str,
    password: str,
    db: Session = Depends(get_db)
):
    """Test connection to a supplier with provided credentials"""
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    # Create config from supplier
    config_dict = supplier.config if isinstance(supplier.config, dict) else {}

    config = SupplierConfig(
        name=supplier.name,
        display_name=supplier.display_name,
        base_url=supplier.base_url,
        login_url=supplier.login_url or supplier.base_url,
        username_selector=config_dict.get("username_selector", "input[name='username']"),
        password_selector=config_dict.get("password_selector", "input[name='password']"),
        login_button_selector=config_dict.get("login_button_selector", "button[type='submit']"),
        search_input_selector=config_dict.get("search_input_selector", "input[name='search']"),
        search_button_selector=config_dict.get("search_button_selector", "button[type='submit']"),
        product_result_selector=config_dict.get("product_result_selector", ".product-item"),
        product_name_selector=config_dict.get("product_name_selector", ".product-name"),
        product_price_selector=config_dict.get("product_price_selector", ".price"),
        product_availability_selector=config_dict.get("product_availability_selector", ".availability"),
        product_url_selector=config_dict.get("product_url_selector", "a.product-link"),
        add_to_cart_selector=config_dict.get("add_to_cart_selector", ".add-to-cart"),
        cart_url=config_dict.get("cart_url", "/cart"),
        extra_config=config_dict
    )

    # Test login
    try:
        success = await supplier_service.login_supplier(supplier.name, config, username, password)
        await supplier_service.cleanup_all()

        if success:
            return {
                "success": True,
                "message": f"Successfully connected to {supplier.display_name}"
            }
        else:
            return {
                "success": False,
                "message": f"Failed to connect to {supplier.display_name}. Please check your credentials."
            }
    except Exception as e:
        await supplier_service.cleanup_all()
        return {
            "success": False,
            "message": f"Connection error: {str(e)}"
        }