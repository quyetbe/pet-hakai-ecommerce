"""
Shopping Cart Service.
Manages session-based cart state and performs exact financial calculations
for both Live Pets and Pet Supplies/Products.
"""

import logging
from decimal import Decimal
from typing import Dict, Any, Tuple, Optional
from app.models.pet import Pet
from app.models.product import Product
from app.services.pet_service import PetService
from app.services.product_service import ProductService

logger = logging.getLogger(__name__)

# Standard shipping fee in VND
STANDARD_SHIPPING_FEE = Decimal("50000.00")
FREE_SHIPPING_THRESHOLD = Decimal("5000000.00")


def format_vnd(amount: Decimal) -> str:
    """Formats Decimal amount as Vietnamese currency string."""
    return f"{int(amount):,} ₫".replace(",", ".")


def mark_session_modified(session: Any) -> None:
    """Safely marks session as modified if attribute exists."""
    if hasattr(session, "modified"):
        session.modified = True


class CartService:
    """Service layer for shopping cart operations."""

    @staticmethod
    def get_cart_session(session: dict) -> dict:
        """Returns or initializes the cart dictionary in session."""
        if "cart" not in session or not isinstance(session["cart"], dict):
            session["cart"] = {}
        return session["cart"]

    @staticmethod
    def get_cart_details(session: dict) -> Dict[str, Any]:
        """
        Retrieves hydrated cart details with real-time pet and product data from database.
        
        Returns:
            Dict containing 'items', 'item_list', 'subtotal', 'shipping_fee', 'total_amount',
            'formatted_subtotal', 'formatted_shipping_fee', 'formatted_total_amount',
            'total_items', 'free_shipping_eligible', 'is_free_shipping'
        """
        cart_map = CartService.get_cart_session(session)
        items_list = []
        subtotal = Decimal("0.00")
        total_items = 0

        keys_to_remove = []

        for item_key, qty in list(cart_map.items()):
            try:
                qty = int(qty)
                if qty <= 0:
                    keys_to_remove.append(item_key)
                    continue

                # Check if product or pet
                if str(item_key).startswith("prod_"):
                    product_id = int(str(item_key).replace("prod_", ""))
                    prod = ProductService.get_product_by_id(product_id)
                    if not prod:
                        keys_to_remove.append(item_key)
                        continue

                    unit_price = Decimal(str(prod.price))
                    item_subtotal = unit_price * qty
                    subtotal += item_subtotal
                    total_items += qty

                    items_list.append({
                        "key": item_key,
                        "item_type": "product",
                        "pet_id": None,
                        "product_id": prod.id,
                        "name": prod.name,
                        "subtitle": f"Thương hiệu: {prod.brand}",
                        "category_name": prod.category.name if prod.category else "Phụ kiện",
                        "image_url": prod.image_url,
                        "unit_price": unit_price,
                        "formatted_unit_price": format_vnd(unit_price),
                        "quantity": qty,
                        "stock_quantity": prod.stock_quantity,
                        "subtotal": item_subtotal,
                        "formatted_subtotal": format_vnd(item_subtotal),
                        "is_available": prod.is_available,
                        "has_sufficient_stock": prod.stock_quantity >= qty,
                    })

                else:
                    # Live Pet
                    pet_id = int(str(item_key).replace("pet_", ""))
                    pet = PetService.get_pet_by_id(pet_id)
                    if not pet:
                        keys_to_remove.append(item_key)
                        continue

                    unit_price = Decimal(str(pet.price))
                    item_subtotal = unit_price * qty
                    subtotal += item_subtotal
                    total_items += qty

                    items_list.append({
                        "key": item_key,
                        "item_type": "pet",
                        "pet_id": pet.id,
                        "product_id": None,
                        "name": pet.name,
                        "breed": pet.breed,
                        "subtitle": f"Giống: {pet.breed} ({pet.age_months} tháng tuổi)",
                        "category_name": pet.category.name if pet.category else "Thú cưng",
                        "image_url": pet.image_url,
                        "unit_price": unit_price,
                        "formatted_unit_price": format_vnd(unit_price),
                        "quantity": qty,
                        "stock_quantity": pet.stock_quantity,
                        "subtotal": item_subtotal,
                        "formatted_subtotal": format_vnd(item_subtotal),
                        "is_available": pet.is_available,
                        "has_sufficient_stock": pet.stock_quantity >= qty,
                    })

            except (ValueError, TypeError) as err:
                logger.warning("Invalid cart item entry %s: %s", item_key, err)
                keys_to_remove.append(item_key)

        # Cleanup invalid keys
        for k in keys_to_remove:
            cart_map.pop(k, None)
        if keys_to_remove:
            mark_session_modified(session)

        # Shipping fee: Free if subtotal >= threshold or subtotal == 0
        if subtotal >= FREE_SHIPPING_THRESHOLD or subtotal == Decimal("0.00"):
            shipping_fee = Decimal("0.00")
        else:
            shipping_fee = STANDARD_SHIPPING_FEE

        total_amount = subtotal + shipping_fee
        is_free_ship = shipping_fee == Decimal("0.00") and subtotal > 0

        return {
            "items": items_list,
            "item_list": items_list,
            "subtotal": subtotal,
            "formatted_subtotal": format_vnd(subtotal),
            "shipping_fee": shipping_fee,
            "formatted_shipping_fee": format_vnd(shipping_fee) if shipping_fee > 0 else "Miễn phí",
            "is_free_shipping": is_free_ship,
            "free_shipping_eligible": is_free_ship,
            "total_amount": total_amount,
            "formatted_total_amount": format_vnd(total_amount),
            "total_items": total_items,
            "free_shipping_threshold": FREE_SHIPPING_THRESHOLD,
            "formatted_free_shipping_threshold": format_vnd(FREE_SHIPPING_THRESHOLD),
        }

    @staticmethod
    def add_to_cart(
        session: dict,
        item_id: Optional[int] = None,
        quantity: int = 1,
        item_type: str = "pet",
        pet_id: Optional[int] = None,
        product_id: Optional[int] = None,
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Adds a pet or product to session shopping cart.
        
        Returns:
            Tuple[bool, str, Dict[str, Any]]: (success, message, cart_details)
        """
        actual_id = item_id or product_id or pet_id
        if not actual_id or quantity <= 0:
            return False, "Số lượng hoặc ID không hợp lệ.", CartService.get_cart_details(session)

        if product_id is not None:
            item_type = "product"

        cart_map = CartService.get_cart_session(session)

        if item_type == "product":
            key = f"prod_{actual_id}"
            is_valid, msg = ProductService.check_product_stock(actual_id, quantity)
            if not is_valid:
                return False, msg, CartService.get_cart_details(session)

            current_qty = cart_map.get(key, 0)
            new_qty = current_qty + quantity

            is_valid_total, msg_total = ProductService.check_product_stock(actual_id, new_qty)
            if not is_valid_total:
                return False, msg_total, CartService.get_cart_details(session)

            cart_map[key] = new_qty
            mark_session_modified(session)
            return True, "Đã thêm sản phẩm vào giỏ hàng thành công!", CartService.get_cart_details(session)

        else:
            # Pet item
            key = str(actual_id)
            is_valid, msg = PetService.check_pet_stock(actual_id, quantity)
            if not is_valid:
                return False, msg, CartService.get_cart_details(session)

            current_qty = cart_map.get(key, cart_map.get(f"pet_{actual_id}", 0))
            new_qty = current_qty + quantity

            is_valid_total, msg_total = PetService.check_pet_stock(actual_id, new_qty)
            if not is_valid_total:
                return False, msg_total, CartService.get_cart_details(session)

            cart_map[key] = new_qty
            mark_session_modified(session)
            return True, "Đã thêm bé thú cưng vào giỏ hàng thành công!", CartService.get_cart_details(session)

    @staticmethod
    def update_cart_item(session: dict, item_key: Any, quantity: int) -> Tuple[bool, str, Dict[str, Any]]:
        """Updates the quantity of an item in the cart."""
        cart_map = CartService.get_cart_session(session)
        key_str = str(item_key)

        if key_str not in cart_map and f"pet_{key_str}" in cart_map:
            key_str = f"pet_{key_str}"

        if key_str not in cart_map:
            return False, "Sản phẩm không tồn tại trong giỏ hàng.", CartService.get_cart_details(session)

        if quantity <= 0:
            cart_map.pop(key_str, None)
            mark_session_modified(session)
            return True, "Đã xóa sản phẩm khỏi giỏ hàng.", CartService.get_cart_details(session)

        # Validate stock
        if key_str.startswith("prod_"):
            prod_id = int(key_str.replace("prod_", ""))
            is_valid, msg = ProductService.check_product_stock(prod_id, quantity)
            if not is_valid:
                return False, msg, CartService.get_cart_details(session)
        else:
            pet_id = int(key_str.replace("pet_", ""))
            is_valid, msg = PetService.check_pet_stock(pet_id, quantity)
            if not is_valid:
                return False, msg, CartService.get_cart_details(session)

        cart_map[key_str] = quantity
        mark_session_modified(session)
        return True, "Cập nhật số lượng thành công.", CartService.get_cart_details(session)

    @staticmethod
    def update_quantity(session: dict, pet_id: Any = None, quantity: int = 1, item_key: Any = None) -> Tuple[bool, str, Dict[str, Any]]:
        """Alias for update_cart_item to maintain backwards compatibility with existing tests."""
        key = item_key if item_key is not None else pet_id
        return CartService.update_cart_item(session, key, quantity)

    @staticmethod
    def remove_from_cart(session: dict, item_key: Any = None, pet_id: Any = None) -> Tuple[bool, str, Dict[str, Any]]:
        """Removes an item completely from the cart."""
        cart_map = CartService.get_cart_session(session)
        key_str = str(item_key if item_key is not None else pet_id)

        removed = False
        if key_str in cart_map:
            cart_map.pop(key_str, None)
            removed = True
        elif f"pet_{key_str}" in cart_map:
            cart_map.pop(f"pet_{key_str}", None)
            removed = True

        if removed:
            mark_session_modified(session)
            return True, "Đã xóa sản phẩm khỏi giỏ hàng.", CartService.get_cart_details(session)
        return False, "Sản phẩm không có trong giỏ hàng.", CartService.get_cart_details(session)

    @staticmethod
    def clear_cart(session: dict) -> None:
        """Empties the shopping cart."""
        session["cart"] = {}
        mark_session_modified(session)
