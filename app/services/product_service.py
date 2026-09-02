"""
Product Service.
Handles pet supplies, food, accessories, care products querying,
filtering, search, pagination, and stock validation.
"""

import logging
from decimal import Decimal
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy import or_, desc, asc
from sqlalchemy.exc import SQLAlchemyError
from app.database import db
from app.models.product import Product, ProductCategory
from app.utils.upload import save_pet_image

logger = logging.getLogger(__name__)


class ProductService:
    """Service layer for Pet Supplies and Products operations."""

    @staticmethod
    def get_all_product_categories() -> List[ProductCategory]:
        """Returns all pet product categories."""
        try:
            return ProductCategory.query.order_by(ProductCategory.id.asc()).all()
        except SQLAlchemyError as se:
            logger.error("Error retrieving product categories: %s", str(se))
            return []

    @staticmethod
    def get_product_category_by_slug(slug: str) -> Optional[ProductCategory]:
        """Retrieves a single product category by slug."""
        if not slug:
            return None
        try:
            return ProductCategory.query.filter_by(slug=slug.strip()).first()
        except SQLAlchemyError as se:
            logger.error("Error retrieving product category slug '%s': %s", slug, str(se))
            return None

    @staticmethod
    def get_product_by_id(product_id: int) -> Optional[Product]:
        """Retrieves a product by primary key."""
        if not product_id or product_id <= 0:
            return None
        try:
            return db.session.get(Product, product_id)
        except SQLAlchemyError as se:
            logger.error("Error retrieving product ID %s: %s", product_id, str(se))
            return None

    @staticmethod
    def get_featured_products(limit: int = 8) -> List[Product]:
        """Returns top available products for showcase."""
        try:
            return (
                Product.query.filter(Product.status == "AVAILABLE", Product.stock_quantity > 0)
                .order_by(Product.created_at.desc())
                .limit(limit)
                .all()
            )
        except SQLAlchemyError as se:
            logger.error("Error retrieving featured products: %s", str(se))
            return []

    @staticmethod
    def search_and_filter_products(
        category_id: Optional[int] = None,
        query: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        sort_by: Optional[str] = "newest",
        page: int = 1,
        per_page: int = 12,
    ) -> Dict[str, Any]:
        """
        Searches and filters pet supplies/products with pagination.
        
        Returns:
            Dict containing pagination items and metadata.
        """
        try:
            base_query = Product.query.filter(Product.status.in_(["AVAILABLE", "SOLD_OUT"]))

            if category_id:
                base_query = base_query.filter(Product.category_id == category_id)

            if query and query.strip():
                clean_q = f"%{query.strip()}%"
                base_query = base_query.filter(
                    or_(Product.name.ilike(clean_q), Product.brand.ilike(clean_q), Product.description.ilike(clean_q))
                )

            if min_price is not None and min_price >= 0:
                base_query = base_query.filter(Product.price >= min_price)
            if max_price is not None and max_price > 0:
                base_query = base_query.filter(Product.price <= max_price)

            if sort_by == "price_asc":
                base_query = base_query.order_by(Product.price.asc())
            elif sort_by == "price_desc":
                base_query = base_query.order_by(Product.price.desc())
            elif sort_by == "oldest":
                base_query = base_query.order_by(Product.created_at.asc())
            else:  # newest
                base_query = base_query.order_by(Product.created_at.desc())

            pagination = base_query.paginate(page=page, per_page=per_page, error_out=False)

            return {
                "items": pagination.items,
                "total": pagination.total,
                "page": pagination.page,
                "pages": pagination.pages,
                "has_prev": pagination.has_prev,
                "has_next": pagination.has_next,
                "prev_num": pagination.prev_num,
                "next_num": pagination.next_num,
            }
        except SQLAlchemyError as se:
            logger.error("Error filtering products: %s", str(se))
            return {
                "items": [], "total": 0, "page": 1, "pages": 0,
                "has_prev": False, "has_next": False, "prev_num": None, "next_num": None
            }

    @staticmethod
    def check_product_stock(product_id: int, requested_qty: int = 1) -> Tuple[bool, str]:
        """Validates product availability and stock quantity."""
        if requested_qty <= 0:
            return False, "Số lượng yêu cầu không hợp lệ."

        prod = ProductService.get_product_by_id(product_id)
        if not prod:
            return False, "Không tìm thấy sản phẩm."

        if prod.status != "AVAILABLE":
            return False, f"Sản phẩm '{prod.name}' hiện đang tạm ngừng bán."

        if prod.stock_quantity < requested_qty:
            return False, f"Sản phẩm '{prod.name}' chỉ còn {prod.stock_quantity} món trong kho."

        return True, "Sẵn sàng."

    @staticmethod
    def create_product(
        name: str,
        category_id: int,
        price: float,
        stock_quantity: int = 10,
        brand: str = "Pet Hakai",
        description: Optional[str] = None,
        image_url: Optional[str] = None,
        image_file: Any = None,
        status: str = "AVAILABLE",
    ) -> Tuple[Optional[Product], Optional[str]]:
        """Creates a new pet product."""
        if not name or len(name.strip()) < 2:
            return None, "Tên sản phẩm phải có ít nhất 2 ký tự."

        if not category_id:
            return None, "Vui lòng chọn danh mục sản phẩm."

        try:
            price_val = Decimal(str(price))
            if price_val < Decimal("0.00"):
                return None, "Giá bán không thể âm."
        except Exception:
            return None, "Giá bán không hợp lệ."

        final_image = (image_url or "").strip()
        if image_file and hasattr(image_file, "filename") and image_file.filename:
            try:
                final_image = save_pet_image(image_file)
            except Exception as e:
                logger.error("Failed uploading product image: %s", str(e))

        if not final_image:
            final_image = "https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80"

        try:
            prod = Product(
                name=name.strip(),
                category_id=category_id,
                brand=brand.strip() if brand else "Pet Hakai",
                price=price_val,
                stock_quantity=max(0, int(stock_quantity)),
                description=description.strip() if description else "",
                image_url=final_image,
                status=status if status in ("AVAILABLE", "SOLD_OUT", "HIDDEN") else "AVAILABLE",
            )
            db.session.add(prod)
            db.session.commit()
            return prod, None
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Database error creating product: %s", str(se))
            return None, "Lỗi cơ sở dữ liệu khi tạo sản phẩm."

    @staticmethod
    def update_product(
        product_id: int,
        name: str,
        category_id: int,
        price: float,
        stock_quantity: int = 10,
        brand: str = "Pet Hakai",
        description: Optional[str] = None,
        image_url: Optional[str] = None,
        image_file: Any = None,
        status: str = "AVAILABLE",
    ) -> Tuple[Optional[Product], Optional[str]]:
        """Updates an existing pet product."""
        prod = ProductService.get_product_by_id(product_id)
        if not prod:
            return None, "Không tìm thấy sản phẩm yêu cầu."

        if not name or len(name.strip()) < 2:
            return None, "Tên sản phẩm phải có ít nhất 2 ký tự."

        if not category_id:
            return None, "Vui lòng chọn danh mục sản phẩm."

        try:
            price_val = Decimal(str(price))
            if price_val < Decimal("0.00"):
                return None, "Giá bán không thể âm."
        except Exception:
            return None, "Giá bán không hợp lệ."

        final_image = prod.image_url
        if image_file and hasattr(image_file, "filename") and image_file.filename:
            try:
                final_image = save_pet_image(image_file)
            except Exception as e:
                logger.error("Failed uploading product image: %s", str(e))
        elif image_url and image_url.strip():
            final_image = image_url.strip()

        try:
            prod.name = name.strip()
            prod.category_id = category_id
            prod.brand = brand.strip() if brand else "Pet Hakai"
            prod.price = price_val
            prod.stock_quantity = max(0, int(stock_quantity))
            prod.description = description.strip() if description else ""
            prod.image_url = final_image
            prod.status = status if status in ("AVAILABLE", "SOLD_OUT", "HIDDEN") else "AVAILABLE"

            db.session.commit()
            return prod, None
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Database error updating product %s: %s", product_id, str(se))
            return None, "Lỗi cơ sở dữ liệu khi cập nhật sản phẩm."

    @staticmethod
    def delete_product(product_id: int) -> Tuple[bool, str]:
        """Deletes or archives a product from database."""
        prod = ProductService.get_product_by_id(product_id)
        if not prod:
            return False, "Không tìm thấy sản phẩm."

        try:
            db.session.delete(prod)
            db.session.commit()
            return True, f"Đã xóa sản phẩm '{prod.name}' thành công."
        except SQLAlchemyError as se:
            db.session.rollback()
            # If constrained, archive it
            try:
                prod.status = "HIDDEN"
                db.session.commit()
                return True, f"Đã ẩn sản phẩm '{prod.name}' khỏi cửa hàng."
            except Exception as e2:
                db.session.rollback()
                logger.error("Failed archiving product %s: %s", product_id, str(e2))
                return False, "Không thể xóa sản phẩm."

    @staticmethod
    def toggle_product_status(product_id: int) -> Tuple[bool, str]:
        """Toggles product status between AVAILABLE and HIDDEN."""
        prod = ProductService.get_product_by_id(product_id)
        if not prod:
            return False, "Không tìm thấy sản phẩm."

        try:
            if prod.status == "AVAILABLE":
                prod.status = "HIDDEN"
                msg = f"Đã ẩn sản phẩm '{prod.name}'."
            else:
                prod.status = "AVAILABLE"
                msg = f"Đã kích hoạt hiển thị sản phẩm '{prod.name}'."

            db.session.commit()
            return True, msg
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Error toggling product status %s: %s", product_id, str(se))
            return False, "Lỗi khi đổi trạng thái sản phẩm."

    @staticmethod
    def get_all_products_admin(
        query: Optional[str] = None,
        category_id: Optional[int] = None,
        status: Optional[str] = None,
        page: int = 1,
        per_page: int = 15,
    ) -> Dict[str, Any]:
        """Returns paginated product list for Admin dashboard."""
        try:
            base = Product.query
            if query and query.strip():
                clean_q = f"%{query.strip()}%"
                base = base.filter(
                    or_(Product.name.ilike(clean_q), Product.brand.ilike(clean_q), Product.description.ilike(clean_q))
                )
            if category_id:
                base = base.filter(Product.category_id == category_id)
            if status and status in ("AVAILABLE", "SOLD_OUT", "HIDDEN"):
                base = base.filter(Product.status == status)

            base = base.order_by(Product.created_at.desc())
            pagination = base.paginate(page=page, per_page=per_page, error_out=False)

            return {
                "items": pagination.items,
                "total": pagination.total,
                "page": pagination.page,
                "pages": pagination.pages,
                "has_prev": pagination.has_prev,
                "has_next": pagination.has_next,
                "prev_num": pagination.prev_num,
                "next_num": pagination.next_num,
            }
        except SQLAlchemyError as se:
            logger.error("Error fetching admin products: %s", str(se))
            return {"items": [], "total": 0, "page": 1, "pages": 0, "has_prev": False, "has_next": False, "prev_num": None, "next_num": None}
