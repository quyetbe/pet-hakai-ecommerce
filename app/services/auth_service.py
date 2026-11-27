"""
Authentication Service.
Handles user registration, credential validation, login, and user profile management.
"""

import re
import logging
from typing import Optional, Tuple
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database import db
from app.models.user import User

logger = logging.getLogger(__name__)

# Regular expressions for validation
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_]{3,30}$")


class AuthService:
    """Service layer for authentication business logic."""

    @staticmethod
    def validate_registration_input(
        username: str, email: str, password: str, full_name: str
    ) -> Optional[str]:
        """Validates user registration input fields."""
        if not username or not USERNAME_REGEX.match(username.strip()):
            return "Tên đăng nhập phải từ 3-30 ký tự, chỉ gồm chữ, số và dấu gạch dưới (_)."

        if not email or not EMAIL_REGEX.match(email.strip()):
            return "Địa chỉ email không hợp lệ."

        if not password or len(password.strip()) < 6:
            return "Mật khẩu phải có độ dài tối thiểu 6 ký tự."

        if not full_name or len(full_name.strip()) < 2:
            return "Họ và tên phải có ít nhất 2 ký tự."

        return None

    @staticmethod
    def register_user(
        username: str,
        email: str,
        password: str,
        full_name: str,
        phone: Optional[str] = None,
        address: Optional[str] = None,
        role: str = "CUSTOMER",
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Registers a new user into the database.
        
        Returns:
            Tuple[Optional[User], Optional[str]]: (User object, Error message)
        """
        validation_err = AuthService.validate_registration_input(
            username, email, password, full_name
        )
        if validation_err:
            return None, validation_err

        username = username.strip().lower()
        email = email.strip().lower()
        full_name = full_name.strip()
        phone = phone.strip() if phone else None
        address = address.strip() if address else None

        try:
            # Check existing username or email
            if User.query.filter_by(username=username).first():
                return None, "Tên đăng nhập đã tồn tại trên hệ thống."

            if User.query.filter_by(email=email).first():
                return None, "Email này đã được sử dụng."

            user = User(
                username=username,
                email=email,
                full_name=full_name,
                phone=phone,
                address=address,
                role=role if role in ("CUSTOMER", "MANAGER", "ADMIN") else "CUSTOMER",
            )
            user.set_password(password)

            db.session.add(user)
            db.session.commit()
            logger.info("Successfully registered user '%s' (ID: %d)", user.username, user.id)
            return user, None

        except IntegrityError as ie:
            db.session.rollback()
            logger.error("Integrity error during registration: %s", str(ie))
            return None, "Tên đăng nhập hoặc email đã tồn tại."
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Database error during registration: %s", str(se))
            return None, "Lỗi kết nối cơ sở dữ liệu. Vui lòng thử lại sau."
        except Exception as e:
            db.session.rollback()
            logger.error("Unexpected error in register_user: %s", str(e))
            return None, "Đã xảy ra lỗi không xác định. Vui lòng thử lại."

    @staticmethod
    def authenticate_user(
        username_or_email: str, password: str
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Authenticates a user with username/email and password.
        
        Returns:
            Tuple[Optional[User], Optional[str]]: (User object, Error message)
        """
        if not username_or_email or not str(username_or_email).strip():
            return None, "Email không được để trống"

        if not password or not str(password).strip():
            return None, "Mật khẩu không được để trống."

        identifier = username_or_email.strip()

        try:
            # Find by username or email (case-insensitive)
            user = (
                User.query.filter(
                    (User.username.ilike(identifier)) | (User.email.ilike(identifier))
                ).first()
            )

            if not user or not user.check_password(password):
                return None, "Sai tên đăng nhập hoặc mật khẩu."

            logger.info("User '%s' authenticated successfully.", user.username)
            return user, None

        except SQLAlchemyError as se:
            logger.error("Database error during login: %s", str(se))
            return None, "Lỗi kết nối cơ sở dữ liệu. Vui lòng thử lại sau."
        except Exception as e:
            logger.error("Unexpected error during login: %s", str(e))
            return None, "Đã xảy ra lỗi trong quá trình xác thực."

    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[User]:
        """Retrieves a user by primary key."""
        if not user_id or user_id <= 0:
            return None
        try:
            return db.session.get(User, user_id)
        except SQLAlchemyError as se:
            logger.error("Error retrieving user by ID %s: %s", user_id, str(se))
            return None

    @staticmethod
    def get_user_by_username(username: str) -> Optional[User]:
        """Retrieves a user by username (case-insensitive)."""
        if not username:
            return None
        try:
            return User.query.filter(User.username.ilike(username.strip())).first()
        except Exception as e:
            logger.error("Error retrieving user by username '%s': %s", username, str(e))
            return None

    @staticmethod
    def update_user_role(
        user_id: int, new_role: str, current_admin_id: int
    ) -> Tuple[bool, Optional[str]]:
        """
        Updates the role of a user (CUSTOMER, MANAGER, ADMIN).
        Only accessible by administrators.
        Prevents admin from demoting themselves to avoid lockout.
        """
        new_role = (new_role or "").strip().upper()
        if new_role not in ("CUSTOMER", "MANAGER", "ADMIN"):
            return False, f"Vai trò '{new_role}' không hợp lệ."

        if user_id == current_admin_id and new_role != "ADMIN":
            return False, "Bạn không thể tự hạ quyền Quản trị viên (Admin) của chính mình."

        user = db.session.get(User, user_id)
        if not user:
            return False, "Không tìm thấy tài khoản người dùng."

        try:
            user.role = new_role
            db.session.commit()
            logger.info("Admin ID %d updated User ID %d to role %s", current_admin_id, user_id, new_role)
            return True, f"Cập nhật vai trò tài khoản '{user.username}' thành '{new_role}' thành công."
        except Exception as e:
            db.session.rollback()
            logger.error("Error updating user role for User %d: %s", user_id, str(e))
            return False, "Lỗi cơ sở dữ liệu khi cập nhật vai trò người dùng."

    @staticmethod
    def get_all_users_admin(
        query: str = "",
        role: str = "",
        page: int = 1,
        per_page: int = 15,
    ) -> dict:
        """
        Retrieves paginated user accounts for administration.
        """
        q = User.query

        if query:
            search = f"%{query.strip()}%"
            q = q.filter(
                (User.username.ilike(search))
                | (User.email.ilike(search))
                | (User.full_name.ilike(search))
                | (User.phone.ilike(search))
            )

        if role and role.upper() in ("CUSTOMER", "MANAGER", "ADMIN"):
            q = q.filter(User.role == role.upper())

        q = q.order_by(User.id.desc())
        pagination = q.paginate(page=page, per_page=per_page, error_out=False)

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
