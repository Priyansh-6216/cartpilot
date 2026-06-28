from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
import csv
import io
from app.database import get_db
from app.services.product_matcher import ProductMatcher
from app.suppliers.service import supplier_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

from pydantic import BaseModel

class SearchRequest(BaseModel):
    product_name: str
    quantity: int = 1

class OrderRequest(BaseModel):
    product_name: str
    quantity: int
    supplier_preference: Optional[str] = None

@router.post("/search")
async def search_products(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    """
    Search for a product across all enabled suppliers (loaded from .env) and return the best matches
    """
    print("=== search_products called ===", flush=True)
    try:
        # Get all suppliers loaded from environment variables
        suppliers = supplier_service._suppliers  # Access the loaded suppliers directly

        if not suppliers:
            raise HTTPException(status_code=404, detail="No suppliers configured in .env file")

        # Search each supplier
        supplier_results = {}
        for supplier in suppliers:
            try:
                # Search for product using supplier config from environment
                products = await supplier_service.search_product(supplier.name, request.product_name)
                supplier_results[supplier.name] = products
                logger.info(f"Searched {supplier.display_name}: found {len(products)} products")

            except Exception as e:
                logger.error(f"Error searching supplier {supplier.name}: {str(e)}")
                supplier_results[supplier.name] = []  # Continue with other suppliers

        # Find best matches using product matcher
        matches = ProductMatcher.find_best_matches(request.product_name, supplier_results)

        # Format response
        response = {
            "query": request.product_name,
            "quantity": request.quantity,
            "results": {}
        }

        for supplier_name, product_matches in matches.items():
            # Find the supplier's display name
            supplier_obj = next((s for s in suppliers if s.name == supplier_name), None)
            display_name = supplier_obj.display_name if supplier_obj else supplier_name

            response["results"][display_name] = [
                {
                    "product_name": match.product_name,
                    "brand": match.brand,
                    "size": match.size,
                    "price": match.price,
                    "availability": match.availability,
                    "url": match.url,
                    "confidence_score": match.confidence_score,
                    "match_reason": match.match_reason
                }
                for match in product_matches[:5]  # Top 5 matches per supplier
            ]

        return response

    except Exception as e:
        logger.error(f"Error in product search: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/order")
async def place_order(
    request: OrderRequest,
    db: Session = Depends(get_db)
):
    """
    Place an order for a product with the best available supplier
    """
    try:
        # Search for product first
        search_result = await search_products(SearchRequest(product_name=request.product_name, quantity=request.quantity), db)

        # Determine best supplier and product
        best_match = None
        best_supplier_display_name = None
        best_score = 0

        # Convert display names back to internal names for supplier_service lookup
        display_to_internal = {}
        for supplier in supplier_service._suppliers:
            display_to_internal[supplier.display_name] = supplier.name

        for supplier_display_name, products in search_result["results"].items():
            # Skip if we have a preference and this isn't it
            if request.supplier_preference and supplier_display_name != request.supplier_preference:
                continue

            for product in products:
                if product["confidence_score"] > best_score:
                    best_score = product["confidence_score"]
                    best_match = product
                    best_supplier_display_name = supplier_display_name

        if not best_match or best_score < 50:  # Require at least 50% confidence
            raise HTTPException(
                status_code=404,
                detail=f"No suitable match found for '{request.product_name}' (best confidence: {best_score}%)"
            )

        # Get internal supplier name
        best_supplier_name = display_to_internal.get(best_supplier_display_name)
        if not best_supplier_name:
            raise HTTPException(status_code=404, detail=f"Supplier configuration not found for {best_supplier_display_name}")

        # Get supplier config
        config = supplier_service.get_supplier_config(best_supplier_name)
        if not config:
            raise HTTPException(status_code=404, detail=f"Supplier {best_supplier_name} not properly configured")

        # Login to the selected supplier
        login_success = await supplier_service.login_supplier(best_supplier_name)
        if not login_success:
            raise HTTPException(status_code=401, detail=f"Failed to login to {best_supplier_display_name}")

        # Add to cart
        add_success = await supplier_service.add_to_cart(
            best_supplier_name,
            best_match,
            request.quantity
        )

        if not add_success:
            raise HTTPException(status_code=500, detail=f"Failed to add {request.product_name} to cart")

        # Record order in database (optional)
        from app.database.models import OrderHistory, Supplier
        supplier_db = db.query(Supplier).filter(Supplier.name == best_supplier_name).first()
        if supplier_db:
            order_record = OrderHistory(
                product_name=request.product_name,
                quantity=request.quantity,
                supplier_id=supplier_db.id,
                status="success",
                message=f"Added {request.quantity} x {request.product_name} to cart"
            )
            db.add(order_record)
            db.commit()

        return {
            "success": True,
            "message": f"Successfully added {request.quantity} x {best_match['product_name']} to {best_supplier_display_name} cart",
            "supplier": best_supplier_display_name,
            "product": best_match,
            "quantity": request.quantity
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error placing order: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/suppliers")
async def get_suppliers():
    """Get list of configured suppliers from .env file"""
    suppliers = []
    for supplier in supplier_service._suppliers:
        suppliers.append({
            "name": supplier.name,
            "display_name": supplier.display_name,
            "base_url": supplier.base_url,
            "login_url": supplier.login_url,
            # Don't expose credentials or selectors in API response
        })
    return suppliers

@router.post("/suppliers/{supplier_name}/test-login")
async def test_supplier_login(
    supplier_name: str,
    username: str,
    password: str
):
    """Test login credentials for a supplier (uses credentials from params, not .env)"""
    try:
        # Temporarily override the credentials for testing
        # Find the supplier in our loaded list
        supplier_obj = next((s for s in supplier_service._suppliers if s.name == supplier_name.lower()), None)
        if not supplier_obj:
            raise HTTPException(status_code=404, detail="Supplier not found")

        # Create a temporary config with test credentials
        from app.suppliers.base_adapter import SupplierConfig
        test_config = SupplierConfig(
            name=supplier_obj.name,
            display_name=supplier_obj.display_name,
            base_url=supplier_obj.base_url,
            login_url=supplier_obj.login_url,
            username_selector=supplier_obj.selectors["username_selector"],
            password_selector=supplier_obj.selectors["password_selector"],
            login_button_selector=supplier_obj.selectors["login_button_selector"],
            search_input_selector=supplier_obj.selectors["search_input_selector"],
            search_button_selector=supplier_obj.selectors["search_button_selector"],
            product_result_selector=supplier_obj.selectors["product_result_selector"],
            product_name_selector=supplier_obj.selectors["product_name_selector"],
            product_price_selector=supplier_obj.selectors["product_price_selector"],
            product_availability_selector=supplier_obj.selectors["product_availability_selector"],
            product_url_selector=supplier_obj.selectors["product_url_selector"],
            add_to_cart_selector=supplier_obj.selectors["add_to_cart_selector"],
            cart_url=supplier_obj.selectors["cart_url"],
            extra_config={}
        )

        # Test login with provided credentials
        success = await supplier_service.login_supplier(supplier_name)
        # Note: The login_supplier method uses credentials from .env, not the parameters
        # For a true test, we'd need to modify the service to accept temporary credentials
        # For now, we'll just test with the stored credentials (which is what we want for validation)

        # Actually, let's create a direct test using the adapter
        from app.suppliers.base_adapter import BaseSupplierAdapter
        # We need to test with the provided credentials, not the stored ones
        # Let's get the adapter and test login directly

        # Reset the adapter to avoid using cached login state
        cache_key = supplier_name.lower()
        if cache_key in supplier_service._adapters:
            del supplier_service._adapters[cache_key]

        # Get fresh adapter
        adapter = supplier_service.get_adapter(supplier_name)
        # Override credentials temporarily
        test_result = await adapter.login(username, password)
        await adapter.cleanup()  # Clean up after test

        if test_result:
            return {
                "success": True,
                "message": f"Login successful for {supplier_obj.display_name}"
            }
        else:
            return {
                "success": False,
                "message": f"Login failed for {supplier_obj.display_name}. Please check your credentials."
            }
    except Exception as e:
        logger.error(f"Error testing supplier login: {str(e)}")
        return {
            "success": False,
            "message": f"Connection error: {str(e)}"
        }