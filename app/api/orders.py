from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.database.models import OrderHistory, Supplier
from datetime import datetime

router = APIRouter(
    prefix="/api/orders",
    tags=["orders"]
)

@router.get("/", response_model=List[dict])
def get_orders(
    skip: int = 0,
    limit: int = 100,
    supplier_id: Optional[int] = Query(None, description="Filter by supplier ID"),
    start_date: Optional[datetime] = Query(None, description="Filter orders after this date"),
    end_date: Optional[datetime] = Query(None, description="Filter orders before this date"),
    db: Session = Depends(get_db)
):
    """
    Retrieve order history with optional filtering.
    """
    query = db.query(OrderHistory)

    if supplier_id is not None:
        query = query.filter(OrderHistory.supplier_id == supplier_id)
    if start_date:
        query = query.filter(OrderHistory.ordered_at >= start_date)
    if end_date:
        query = query.filter(OrderHistory.ordered_at <= end_date)

    orders = query.order_by(OrderHistory.ordered_at.desc()).offset(skip).limit(limit).all()

    # Convert to dict for JSON response
    result = []
    for order in orders:
        supplier = db.query(Supplier).filter(Supplier.id == order.supplier_id).first()
        result.append({
            "id": order.id,
            "product_name": order.product_name,
            "quantity": order.quantity,
            "supplier": supplier.display_name if supplier else f"Unknown (ID: {order.supplier_id})",
            "status": order.status,
            "message": order.message,
            "ordered_at": order.ordered_at.isoformat() if order.ordered_at else None
        })

    return result

@router.get("/{order_id}", response_model=dict)
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific order by ID.
    """
    order = db.query(OrderHistory).filter(OrderHistory.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    supplier = db.query(Supplier).filter(Supplier.id == order.supplier_id).first()
    return {
        "id": order.id,
        "product_name": order.product_name,
        "quantity": order.quantity,
        "supplier": supplier.display_name if supplier else f"Unknown (ID: {order.supplier_id})",
        "status": order.status,
        "message": order.message,
        "ordered_at": order.ordered_at.isoformat() if order.ordered_at else None
    }

@router.get("/supplier/{supplier_name}", response_model=List[dict])
def get_orders_by_supplier(
    supplier_name: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get order history for a specific supplier by name.
    """
    supplier = db.query(Supplier).filter(Supplier.name == supplier_name.lower()).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    orders = db.query(OrderHistory).filter(OrderHistory.supplier_id == supplier.id)\
        .order_by(OrderHistory.ordered_at.desc()).offset(skip).limit(limit).all()

    result = []
    for order in orders:
        result.append({
            "id": order.id,
            "product_name": order.product_name,
            "quantity": order.quantity,
            "supplier": supplier.display_name,
            "status": order.status,
            "message": order.message,
            "ordered_at": order.ordered_at.isoformat() if order.ordered_at else None
        })

    return result