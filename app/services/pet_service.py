"""
Pet Service.
Handles pet catalog querying, filtering, search, pagination, stock checks,
and Admin CRUD operations (Create, Read, Update, Delete).
"""

import logging
from decimal import Decimal
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy import or_, desc, asc
from sqlalchemy.exc import SQLAlchemyError
from app.database import db
from app.models.pet import Pet, Category
from app.utils.upload import save_pet_image

logger = logging.getLogger(__name__)


class PetService:
    """Service layer for Pet and Category operations."""

    @staticmethod
    def get_all_categories() -> List[Category]:
        """Returns all available pet categories."""
        try:
            return Category.query.order_by(Category.id.asc()).all()
        except SQLAlchemyError as se:
            logger.error("Error retrieving categories: %s", str(se))
            return []

    @staticmethod
    def get_category_by_slug(slug: str) -> Optional[Category]:
        """Retrieves a single category by URL slug."""
        if not slug:
            return None
        try:
            return Category.query.filter_by(slug=slug.strip()).first()
        except SQLAlchemyError as se:
            logger.error("Error retrieving category slug '%s': %s", slug, str(se))
            return None

    @staticmethod
    def get_category_by_id(category_id: int) -> Optional[Category]:
        """Retrieves category by primary key."""
        try:
            return db.session.get(Category, category_id)
        except Exception as e:
            logger.error("Error getting category ID %s: %s", category_id, str(e))
            return None

    @staticmethod
    def get_featured_pets(limit: int = 6) -> List[Pet]:
        """Returns top available pets for homepage showcase."""
        try:
            return (
                Pet.query.filter(Pet.status == "AVAILABLE", Pet.stock_quantity > 0)
                .order_by(Pet.created_at.desc())
                .limit(limit)
                .all()
            )
        except SQLAlchemyError as se:
            logger.error("Error retrieving featured pets: %s", str(se))
            return []

    @staticmethod
    def get_pet_by_id(pet_id: int) -> Optional[Pet]:
        """Retrieves a pet by ID."""
        if not pet_id or pet_id <= 0:
            return None
        try:
            return db.session.get(Pet, pet_id)
        except SQLAlchemyError as se:
            logger.error("Error retrieving pet ID %s: %s", pet_id, str(se))
            return None

    @staticmethod
    def search_and_filter_pets(
        category_id: Optional[int] = None,
        query: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        gender: Optional[str] = None,
        sort_by: Optional[str] = "newest",
        page: int = 1,
        per_page: int = 10,
    ) -> Dict[str, Any]:
        """
        Searches and filters pets based on multiple criteria with pagination.
        
        Returns:
            Dict with 'items', 'total', 'page', 'pages', 'has_prev', 'has_next'
        """
        try:
            base_query = Pet.query.filter(Pet.status.in_(["AVAILABLE", "SOLD_OUT"]))

            # Category filter
            if category_id:
                base_query = base_query.filter(Pet.category_id == category_id)

            # Text search (name or breed)
            if query and query.strip():
                clean_q = f"%{query.strip()}%"
                base_query = base_query.filter(
                    or_(Pet.name.ilike(clean_q), Pet.breed.ilike(clean_q))
                )

            # Price range filter
            if min_price is not None and min_price >= 0:
                base_query = base_query.filter(Pet.price >= min_price)
            if max_price is not None and max_price > 0:
                base_query = base_query.filter(Pet.price <= max_price)

            # Gender filter
            if gender in ("MALE", "FEMALE"):
                base_query = base_query.filter(Pet.gender == gender)

            # Sorting
            if sort_by == "price_asc":
                base_query = base_query.order_by(Pet.price.asc())
            elif sort_by == "price_desc":
                base_query = base_query.order_by(Pet.price.desc())
            elif sort_by == "oldest":
                base_query = base_query.order_by(Pet.created_at.asc())
            else:  # newest
                base_query = base_query.order_by(Pet.created_at.desc())

            # Pagination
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
            logger.error("Database error during pet search/filter: %s", str(se))
            return {
                "items": [],
                "total": 0,
                "page": 1,
                "pages": 0,
                "has_prev": False,
                "has_next": False,
                "prev_num": None,
                "next_num": None,
            }

    @staticmethod
    def check_pet_stock(pet_id: int, requested_qty: int = 1) -> Tuple[bool, str]:
        """
        Validates whether the pet is available and has sufficient stock.
        
        Returns:
            Tuple[bool, str]: (is_valid, reason)
        """
        if requested_qty <= 0:
            return False, "Số lượng yêu cầu không hợp lệ."

        pet = PetService.get_pet_by_id(pet_id)
        if not pet:
            return False, "Không tìm thấy thông tin thú cưng."

        if pet.status != "AVAILABLE":
            return False, f"Thú cưng '{pet.name}' hiện không có sẵn để bán."

        if pet.stock_quantity < requested_qty:
            return False, f"Thú cưng '{pet.name}' chỉ còn {pet.stock_quantity} bé trong kho."

        return True, "Sẵn sàng."

    # =========================================================================
    # ADMIN CRUD OPERATIONS (Thêm, Sửa, Xóa Thú Cưng)
    # =========================================================================

    @staticmethod
    def get_all_pets_admin(
        query: Optional[str] = None,
        category_id: Optional[int] = None,
        status: Optional[str] = None,
        page: int = 1,
        per_page: int = 15,
    ) -> Dict[str, Any]:
        """Returns paginated list of all pets including SOLD_OUT and HIDDEN for admin management."""
        try:
            base_query = Pet.query

            if category_id:
                base_query = base_query.filter(Pet.category_id == category_id)

            if status:
                base_query = base_query.filter(Pet.status == status)

            if query and query.strip():
                clean_q = f"%{query.strip()}%"
                base_query = base_query.filter(
                    or_(Pet.name.ilike(clean_q), Pet.breed.ilike(clean_q))
                )

            base_query = base_query.order_by(Pet.created_at.desc())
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
            logger.error("Error retrieving admin pets list: %s", str(se))
            return {
                "items": [], "total": 0, "page": 1, "pages": 0,
                "has_prev": False, "has_next": False, "prev_num": None, "next_num": None
            }

    @staticmethod
    def create_pet(
        name: str,
        category_id: int,
        breed: str,
        price: float,
        stock_quantity: int = 1,
        age_months: int = 1,
        gender: str = "MALE",
        description: Optional[str] = None,
        health_status: Optional[str] = None,
        is_vaccinated: bool = True,
        image_url: Optional[str] = None,
        image_file: Any = None,
        status: str = "AVAILABLE",
    ) -> Tuple[Optional[Pet], Optional[str]]:
        """
        Creates a new pet record.
        
        Returns:
            Tuple[Optional[Pet], Optional[str]]: (Created Pet, Error message)
        """
        if not name or len(name.strip()) < 2:
            return None, "Tên thú cưng phải có ít nhất 2 ký tự."

        if not breed or len(breed.strip()) < 2:
            return None, "Giống loài không được để trống."

        if not category_id:
            return None, "Vui lòng chọn danh mục cho thú cưng."

        category = PetService.get_category_by_id(category_id)
        if not category:
            return None, "Danh mục thú cưng không hợp lệ."

        try:
            price_val = Decimal(str(price))
            if price_val < Decimal("0.00"):
                return None, "Giá bán không thể âm."
        except Exception:
            return None, "Giá bán không hợp lệ."

        try:
            stock_val = int(stock_quantity)
            if stock_val < 0:
                return None, "Số lượng tồn kho không thể âm."
        except Exception:
            return None, "Số lượng tồn kho không hợp lệ."

        # Handle Image File Upload or URL
        final_image_url = (image_url or "").strip()
        if image_file and hasattr(image_file, "filename") and image_file.filename:
            try:
                uploaded_path = save_pet_image(image_file)
                if uploaded_path:
                    final_image_url = uploaded_path
            except ValueError as ve:
                return None, str(ve)
            except Exception as e:
                logger.error("Failed to upload pet image: %s", str(e))
                return None, "Lỗi khi tải ảnh lên máy chủ."

        if not final_image_url:
            final_image_url = "https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80"

        try:
            pet = Pet(
                name=name.strip(),
                category_id=category_id,
                breed=breed.strip(),
                age_months=max(1, int(age_months)),
                gender=gender if gender in ("MALE", "FEMALE") else "MALE",
                price=price_val,
                stock_quantity=stock_val,
                description=description.strip() if description else "",
                health_status=health_status.strip() if health_status else "Đã tiêm phòng đầy đủ, sức khỏe tốt",
                is_vaccinated=bool(is_vaccinated),
                image_url=final_image_url,
                status=status if status in ("AVAILABLE", "SOLD_OUT", "HIDDEN") else "AVAILABLE",
            )

            db.session.add(pet)
            db.session.commit()
            logger.info("Admin created new pet '%s' (ID: %d)", pet.name, pet.id)
            return pet, None

        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Database error creating pet: %s", str(se))
            return None, "Lỗi cơ sở dữ liệu khi tạo mới thú cưng."

    @staticmethod
    def update_pet(
        pet_id: int,
        name: str,
        category_id: int,
        breed: str,
        price: float,
        stock_quantity: int,
        age_months: int = 1,
        gender: str = "MALE",
        description: Optional[str] = None,
        health_status: Optional[str] = None,
        is_vaccinated: bool = True,
        image_url: Optional[str] = None,
        image_file: Any = None,
        status: str = "AVAILABLE",
    ) -> Tuple[Optional[Pet], Optional[str]]:
        """
        Updates an existing pet record.
        
        Returns:
            Tuple[Optional[Pet], Optional[str]]: (Updated Pet, Error message)
        """
        pet = PetService.get_pet_by_id(pet_id)
        if not pet:
            return None, "Không tìm thấy thú cưng cần cập nhật."

        if not name or len(name.strip()) < 2:
            return None, "Tên thú cưng phải có ít nhất 2 ký tự."

        if not breed or len(breed.strip()) < 2:
            return None, "Giống loài không được để trống."

        category = PetService.get_category_by_id(category_id)
        if not category:
            return None, "Danh mục thú cưng không hợp lệ."

        try:
            price_val = Decimal(str(price))
            if price_val < Decimal("0.00"):
                return None, "Giá bán không thể âm."
        except Exception:
            return None, "Giá bán không hợp lệ."

        try:
            stock_val = int(stock_quantity)
            if stock_val < 0:
                return None, "Số lượng tồn kho không thể âm."
        except Exception:
            return None, "Số lượng tồn kho không hợp lệ."

        # Handle Image File Upload or URL
        if image_file and hasattr(image_file, "filename") and image_file.filename:
            try:
                uploaded_path = save_pet_image(image_file)
                if uploaded_path:
                    pet.image_url = uploaded_path
            except ValueError as ve:
                return None, str(ve)
            except Exception as e:
                logger.error("Failed to upload pet image: %s", str(e))
                return None, "Lỗi khi tải ảnh lên máy chủ."
        elif image_url and image_url.strip():
            pet.image_url = image_url.strip()

        try:
            pet.name = name.strip()
            pet.category_id = category_id
            pet.breed = breed.strip()
            pet.age_months = max(1, int(age_months))
            pet.gender = gender if gender in ("MALE", "FEMALE") else "MALE"
            pet.price = price_val
            pet.stock_quantity = stock_val
            pet.description = description.strip() if description else ""
            pet.health_status = health_status.strip() if health_status else pet.health_status
            pet.is_vaccinated = bool(is_vaccinated)
            pet.status = status if status in ("AVAILABLE", "SOLD_OUT", "HIDDEN") else pet.status

            # Auto set status to SOLD_OUT if stock is 0 and status was AVAILABLE
            if pet.stock_quantity == 0 and pet.status == "AVAILABLE":
                pet.status = "SOLD_OUT"

            db.session.commit()
            logger.info("Admin updated pet '%s' (ID: %d)", pet.name, pet.id)
            return pet, None

        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Database error updating pet ID %d: %s", pet_id, str(se))
            return None, "Lỗi cơ sở dữ liệu khi cập nhật thông tin thú cưng."

    @staticmethod
    def delete_pet(pet_id: int) -> Tuple[bool, str]:
        """
        Deletes or marks a pet as hidden.
        
        Returns:
            Tuple[bool, str]: (Success, Message)
        """
        pet = PetService.get_pet_by_id(pet_id)
        if not pet:
            return False, "Không tìm thấy thú cưng cần xóa."

        try:
            # If pet is in orders, change status to HIDDEN instead of hard delete to preserve invoice history
            if pet.order_items.count() > 0:
                pet.status = "HIDDEN"
                db.session.commit()
                return True, f"Bé '{pet.name}' đã có lịch sử đơn hàng, hệ thống đã ẩn bé khỏi danh mục bán."
            
            db.session.delete(pet)
            db.session.commit()
            logger.info("Admin deleted pet '%s' (ID: %d)", pet.name, pet_id)
            return True, f"Đã xóa vĩnh viễn thú cưng '{pet.name}' thành công."

        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Database error deleting pet ID %d: %s", pet_id, str(se))
            return False, "Lỗi cơ sở dữ liệu khi xóa thú cưng."

    @staticmethod
    def toggle_pet_status(pet_id: int) -> Tuple[bool, str]:
        """Toggles a pet's status between AVAILABLE and HIDDEN."""
        pet = PetService.get_pet_by_id(pet_id)
        if not pet:
            return False, "Không tìm thấy thú cưng."

        try:
            if pet.status == "AVAILABLE":
                pet.status = "HIDDEN"
            else:
                pet.status = "AVAILABLE"

            db.session.commit()
            return True, f"Đã đổi trạng thái của '{pet.name}' thành {pet.status}."
        except SQLAlchemyError as se:
            db.session.rollback()
            return False, "Lỗi khi cập nhật trạng thái."
