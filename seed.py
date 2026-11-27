"""
Database Seeding Script.
Populates MySQL database with rich, clean seed data:
- Categories (4 live pet categories)
- Users (Admin, Customer)
- 24 Diverse Pets across all categories with high-res photos
- Product Categories (6 pet supply categories)
- 16 Pet Supplies & Products (Food, Pate, Litter, Toys, Cages, Grooming)
"""

import sys
import logging
from decimal import Decimal
from sqlalchemy import text
from app import create_app
from app.database import db, check_database_connection
from app.models.user import User
from app.models.pet import Category, Pet
from app.models.product import ProductCategory, Product

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s")
logger = logging.getLogger("seed")


def seed_database():
    """Executes the full database seeding process."""
    app = create_app("development")

    with app.app_context():
        logger.info("Verifying database connection...")
        if not check_database_connection(app):
            logger.error("Cannot connect to MySQL database on XAMPP. Please ensure MySQL is started.")
            return False

        logger.info("Creating database tables if not exist...")
        db.create_all()

        # Schema migrations
        try:
            db.session.execute(text("ALTER TABLE `categories` ADD COLUMN IF NOT EXISTS `image_url` VARCHAR(500) DEFAULT NULL;"))
            db.session.execute(text("ALTER TABLE `users` MODIFY COLUMN `role` ENUM('CUSTOMER', 'MANAGER', 'ADMIN') NOT NULL DEFAULT 'CUSTOMER';"))
            db.session.commit()
        except Exception:
            db.session.rollback()

        # Seed Default Users (Admin, Manager, Customer)
        users_seed = [
            {
                "username": "admin",
                "email": "admin@pethakai.com",
                "full_name": "Quản Trị Viên",
                "phone": "0901234567",
                "address": "Hà Nội, Việt Nam",
                "role": "ADMIN",
                "password": "123456",
            },
            {
                "username": "manager",
                "email": "manager@pethakai.com",
                "full_name": "Quản Lý Cửa Hàng",
                "phone": "0862140010",
                "address": "Số 456 Đường Kim Mã, Ba Đình, Hà Nội",
                "role": "MANAGER",
                "password": "123456",
            },
            {
                "username": "customer",
                "email": "customer@gmail.com",
                "full_name": "Nguyễn Văn Khách",
                "phone": "0987654321",
                "address": "Số 123 Đường Cầu Giấy, Hà Nội",
                "role": "CUSTOMER",
                "password": "123456",
            },
            {
                "username": "linhdtt",
                "email": "linhdtt@gmail.com",
                "full_name": "Đỗ Thị Thùy Linh",
                "phone": "0912345678",
                "address": "Số 88 Phố Vọng, Hai Bà Trưng, Hà Nội",
                "role": "CUSTOMER",
                "password": "123456",
            },
        ]
        for u_data in users_seed:
            user = User.query.filter((User.username == u_data["username"]) | (User.email == u_data["email"])).first()
            if not user:
                user = User(
                    username=u_data["username"],
                    email=u_data["email"],
                    full_name=u_data["full_name"],
                    phone=u_data["phone"],
                    address=u_data["address"],
                    role=u_data["role"],
                )
                user.set_password(u_data["password"])
                db.session.add(user)
            else:
                user.role = u_data["role"]
                user.full_name = u_data["full_name"]
        db.session.commit()
        logger.info("Users seeded successfully (Admin, Manager, Customer).")

        # 1. Seed Pet Categories
        categories_data = [
            {
                "id": 1,
                "name": "Chó Cảnh",
                "slug": "cho-canh",
                "description": "Các giống chó cảnh thuần chủng, thông minh, trung thành và quấn chủ.",
                "icon": "fa-dog",
                "image_url": "https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 2,
                "name": "Mèo Cảnh",
                "slug": "meo-canh",
                "description": "Các giống mèo cảnh quý tộc, đáng yêu, tính cách hiền lành.",
                "icon": "fa-cat",
                "image_url": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 3,
                "name": "Chim Cảnh",
                "slug": "chim-canh",
                "description": "Các loài chim cảnh hót hay, màu lông rực rỡ và dễ thuần hóa.",
                "icon": "fa-dove",
                "image_url": "https://images.unsplash.com/photo-1552728089-57bdde30beb3?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 4,
                "name": "Thú Nhỏ (Hamster & Thỏ)",
                "slug": "thu-nho",
                "description": "Hamster, thỏ kiểng, bọ ú nhỏ nhắn, dễ nuôi và cực kỳ đáng yêu.",
                "icon": "fa-paw",
                "image_url": "https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?auto=format&fit=crop&w=600&q=80",
            },
        ]

        for cat_info in categories_data:
            existing = Category.query.filter_by(id=cat_info["id"]).first()
            if not existing:
                cat = Category(
                    id=cat_info["id"],
                    name=cat_info["name"],
                    slug=cat_info["slug"],
                    description=cat_info["description"],
                    icon=cat_info["icon"],
                    image_url=cat_info["image_url"],
                )
                db.session.add(cat)
            else:
                existing.name = cat_info["name"]
                existing.slug = cat_info["slug"]
                existing.image_url = cat_info["image_url"]
                existing.icon = cat_info["icon"]

        db.session.commit()
        logger.info("Pet Categories seeded successfully.")

        # 2. Seed Users
        admin = User.query.filter_by(username="admin").first()
        if not admin:
            admin = User(
                username="admin",
                email="admin@pethakai.com",
                full_name="Quản Trị Viên",
                phone="0862140010",
                address="Hà Nội, Việt Nam",
                role="ADMIN",
            )
            admin.set_password("123456")
            db.session.add(admin)
        else:
            admin.set_password("123456")

        customer = User.query.filter_by(username="customer").first()
        if not customer:
            customer = User(
                username="customer",
                email="customer@gmail.com",
                full_name="Nguyễn Văn Khách",
                phone="0987654321",
                address="Số 123 Đường Cầu Giấy, Quận Cầu Giấy, Hà Nội",
                role="CUSTOMER",
            )
            customer.set_password("123456")
            db.session.add(customer)
        else:
            customer.set_password("123456")

        db.session.commit()
        logger.info("Users seeded & password synced successfully (Mật khẩu mặc định: 123456).")

        # 3. Seed 24 Diverse Pets
        pets_data = [
            # Chó Cảnh (Category 1)
            {
                "id": 1, "category_id": 1, "name": "Cún Poodle Tiny Nâu Đỏ", "breed": "Poodle",
                "age_months": 2, "gender": "MALE", "price": Decimal("4500000.00"), "stock_quantity": 3,
                "description": "Bé Poodle Tiny nâu đỏ lông xoăn bồng bềnh, tính cách thông minh, nhanh nhẹn, đã ăn được hạt ngâm mềm.",
                "health_status": "Đã tiêm 2 mũi vaccine 7 bệnh, tẩy giun 2 lần", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 2, "category_id": 1, "name": "Golden Retriever Thuần Chủng", "breed": "Golden Retriever",
                "age_months": 3, "gender": "MALE", "price": Decimal("7800000.00"), "stock_quantity": 2,
                "description": "Bé Golden lông vàng óng ả, khung xương to chắc khỏe, cực kỳ thân thiện và quấn người.",
                "health_status": "Đã tiêm 2 mũi vaccine, có sổ theo dõi sức khỏe và gắn microchip", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1552053831-71594a27632d?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 3, "category_id": 1, "name": "Corgi Pembroke Mông Trái Tim", "breed": "Corgi",
                "age_months": 2, "gender": "FEMALE", "price": Decimal("9500000.00"), "stock_quantity": 2,
                "description": "Bé Corgi chân ngắn mông to trái tim siêu đáng yêu, màu vàng trắng chuẩn tỉ lệ, năng động.",
                "health_status": "Đã tiêm 2 mũi vaccine 7 bệnh, sức khỏe tốt", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1612536057832-2ff7ead58194?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 4, "category_id": 1, "name": "Husky Siberian Mắt Xanh", "breed": "Husky",
                "age_months": 3, "gender": "MALE", "price": Decimal("8200000.00"), "stock_quantity": 2,
                "description": "Husky xám trắng chuẩn form, đôi mắt xanh biếc hút hồn, tính cách vui vẻ, tăng động.",
                "health_status": "Đã tiêm 2 mũi phòng bệnh và sổ giun định kỳ", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 5, "category_id": 1, "name": "Phốc Sóc Pomeranian Trắng", "breed": "Pomeranian",
                "age_months": 2, "gender": "FEMALE", "price": Decimal("6800000.00"), "stock_quantity": 3,
                "description": "Pomeranian mặt gấu lông xù trắng muốt như cục bông gòn, lanh lợi, quấn chủ số một.",
                "health_status": "Tiêm 2 mũi vaccine 5 bệnh, ăn uống khỏe mạnh", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1587402092301-725e37c70fd8?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 6, "category_id": 1, "name": "Shiba Inu Mặt Cười Nhật Bản", "breed": "Shiba Inu",
                "age_months": 3, "gender": "MALE", "price": Decimal("14000000.00"), "stock_quantity": 2,
                "description": "Shiba Inu vàng chuẩn Nhật Bản, gương mặt biết cười, đuôi cuộn tròn, gia phả bố mẹ rõ ràng.",
                "health_status": "Đã tiêm 2 mũi vaccine 7 bệnh, tẩy giun, gắn microchip", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 7, "category_id": 1, "name": "Samoyed Tuyết Trắng Hoàng Tử", "breed": "Samoyed",
                "age_months": 3, "gender": "FEMALE", "price": Decimal("11500000.00"), "stock_quantity": 2,
                "description": "Nàng công chúa Samoyed lông kép dày trắng tuyết, nụ cười Samoyed đặc trưng, ngoan ngoãn.",
                "health_status": "Đã tiêm phòng 2 mũi, bảo hành sức khỏe 15 ngày", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1529429617124-95b109e86bb8?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 8, "category_id": 1, "name": "Beagle Đốm Tai Dài Thông Minh", "breed": "Beagle",
                "age_months": 2, "gender": "MALE", "price": Decimal("5200000.00"), "stock_quantity": 3,
                "description": "Beagle tam thể tai dài cụp, tính cách năng động, khứu giác siêu nhạy, rất thích chơi cùng trẻ nhỏ.",
                "health_status": "Đã tiêm 2 mũi vaccine và tẩy giun định kỳ", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1505628346881-b72b27e84530?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 9, "category_id": 1, "name": "Pug Mặt Xệ Dễ Thương", "breed": "Pug",
                "age_months": 2, "gender": "FEMALE", "price": Decimal("4800000.00"), "stock_quantity": 2,
                "description": "Bé Pug mặt xệ màu fawn ngộ nghĩnh, mắt to tròn long lanh, háu ăn, thích nằm cạnh chủ.",
                "health_status": "Đã tiêm 2 mũi, ăn hạt và pate tốt", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1517849845537-4d257902454a?auto=format&fit=crop&w=600&q=80",
            },

            # Mèo Cảnh (Category 2)
            {
                "id": 10, "category_id": 2, "name": "Mèo Anh Lông Ngắn Bicolor", "breed": "British Shorthair",
                "age_months": 3, "gender": "MALE", "price": Decimal("6200000.00"), "stock_quantity": 4,
                "description": "Mèo Aln màu Bicolor (Xám xanh - Trắng) má bánh bao núng nính, lông dày dặn mượt mà.",
                "health_status": "Đã tiêm 2 mũi vaccine 4 bệnh cho mèo, đã biết dùng thau cát", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 11, "category_id": 2, "name": "Mèo Ragdoll Thuần Chủng", "breed": "Ragdoll",
                "age_months": 4, "gender": "FEMALE", "price": Decimal("12000000.00"), "stock_quantity": 2,
                "description": "Tiểu thư Ragdoll mắt xanh biển thẳm, lông mềm như lụa, tính tình hiền lành như cún con.",
                "health_status": "Đã tiêm đủ 3 mũi vaccine và tiêm phòng dại", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1533738363-b7f9aef128ce?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 12, "category_id": 2, "name": "Mèo Ba Tư Lông Dài Trắng Tuyết", "breed": "Persian",
                "age_months": 3, "gender": "FEMALE", "price": Decimal("5500000.00"), "stock_quantity": 2,
                "description": "Mèo Ba Tư mặt tịt lông dài quý tộc, bộ lông trắng muốt kiêu sa, điềm đạm, thích được vuốt ve.",
                "health_status": "Đã tiêm 2 mũi vaccine, lông móng sạch sẽ", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1518791841217-8f162f1e1131?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 13, "category_id": 2, "name": "Mèo Tai Cụp Scottish Fold", "breed": "Scottish Fold",
                "age_months": 2, "gender": "MALE", "price": Decimal("7500000.00"), "stock_quantity": 3,
                "description": "Bé Scottish Fold tai cụp sát đầu, mặt tròn xoe như quả bóng, màu lông tabby cực đẹp.",
                "health_status": "Đã tiêm 2 mũi vaccine, xương khớp phát triển chuẩn", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1573865526739-10659fec78a5?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 14, "category_id": 2, "name": "Mèo Munchkin Chân Ngắn", "breed": "Munchkin",
                "age_months": 3, "gender": "FEMALE", "price": Decimal("9000000.00"), "stock_quantity": 2,
                "description": "Munchkin chân ngắn lũn cũn, dáng đi lon ton đáng yêu vô đối, thích chạy nhảy và quấn chân chủ.",
                "health_status": "Đã tiêm 2 mũi vaccine 4 bệnh, ăn hạt tốt", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1548802673-380ab8ebc7b7?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 15, "category_id": 2, "name": "Mèo Anh Lông Dài Xám Khói", "breed": "British Longhair",
                "age_months": 3, "gender": "MALE", "price": Decimal("6500000.00"), "stock_quantity": 2,
                "description": "Mèo Ald xám khói bồng bềnh, đuôi xù như chổi lông gà, mắt màu hổ phách sang trọng.",
                "health_status": "Đã tiêm phòng đầy đủ, sức khỏe tuyệt hảo", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1561948955-570b270e7c36?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 16, "category_id": 2, "name": "Mèo Xiêm Thái Mắt Xanh", "breed": "Siamese",
                "age_months": 2, "gender": "FEMALE", "price": Decimal("4200000.00"), "stock_quantity": 3,
                "description": "Mèo Xiêm thuần chủng lông ngắn mượt, các điểm màu chocolate ở tai và mặt, mắt xanh lấp lánh.",
                "health_status": "Đã tiêm 2 mũi vaccine, nhanh nhẹn, thông minh", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1513360309081-38f0762daed1?auto=format&fit=crop&w=600&q=80",
            },

            # Chim Cảnh (Category 3)
            {
                "id": 17, "category_id": 3, "name": "Vẹt Sun Conure Ngực Vàng", "breed": "Sun Conure",
                "age_months": 4, "gender": "MALE", "price": Decimal("3200000.00"), "stock_quantity": 3,
                "description": "Vẹt Sun Conure sắc màu cam vàng rực rỡ, đã thuần người, biết đứng tay và huýt sáo theo nhạc.",
                "health_status": "Lông mượt, xét nghiệm bệnh chim cảnh âm tính", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1552728089-57bdde30beb3?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 18, "category_id": 3, "name": "Vẹt Cockatiel Má Hồng", "breed": "Cockatiel",
                "age_months": 3, "gender": "FEMALE", "price": Decimal("1800000.00"), "stock_quantity": 4,
                "description": "Vẹt Mã Lai má hồng đáng yêu, mào dựng thông minh, thân thiện, dễ tập nói tiếng người.",
                "health_status": "Khỏe mạnh, ăn hạt kê và hạt ngũ cốc tốt", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1618336753974-aae8e04506aa?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 19, "category_id": 3, "name": "Chim Yến Phụng Đa Sắc", "breed": "Budgerigar",
                "age_months": 2, "gender": "MALE", "price": Decimal("350000.00"), "stock_quantity": 8,
                "description": "Yến Phụng nhiều màu sắc sặc sỡ (xanh dương, vàng chanh), dễ nuôi, hót líu lo suốt ngày.",
                "health_status": "Chim tơ khỏe mạnh, lông cánh đều đẹp", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1522858547137-f1dcec554f55?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 20, "category_id": 3, "name": "Chim Chào Mào Hót Đấu Huế", "breed": "Chào Mào",
                "age_months": 6, "gender": "MALE", "price": Decimal("1500000.00"), "stock_quantity": 2,
                "description": "Chào mào gốc Huế bổi lỡ mào cao, yếm khít, giọng hót 6-7 âm vang rền, siêng hót.",
                "health_status": "Đã vào cám cứng, phân đẹp, sung chim", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1444464666168-49d633b86797?auto=format&fit=crop&w=600&q=80",
            },

            # Thú Nhỏ (Category 4)
            {
                "id": 21, "category_id": 4, "name": "Hamster Winter White Bông Tuyết", "breed": "Winter White",
                "age_months": 1, "gender": "MALE", "price": Decimal("150000.00"), "stock_quantity": 12,
                "description": "Hamster Winter White lông trắng muốt như bông tuyết, hiền lành, không cắn tay khi bế.",
                "health_status": "Lông mượt, mắt sáng, ăn hạt ngũ cốc khỏe", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 22, "category_id": 4, "name": "Hamster Bear Vàng Đồng Béo Múp", "breed": "Syrian Hamster",
                "age_months": 2, "gender": "FEMALE", "price": Decimal("180000.00"), "stock_quantity": 10,
                "description": "Hamster Bear kích thước lớn mũm mĩm, màu vàng đồng sang trọng, thích ôm ấp và tích trữ đồ ăn.",
                "health_status": "Khỏe mạnh, vận động chạy bánh xe tốt", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1425082661705-1834bfd09dca?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 23, "category_id": 4, "name": "Thỏ Minilop Tai Cụp Hà Lan", "breed": "Holland Lop",
                "age_months": 2, "gender": "FEMALE", "price": Decimal("850000.00"), "stock_quantity": 4,
                "description": "Thỏ Minilop tai cụp sát má, lông nhung mềm mịn như gấu bông, đã biết đi vệ sinh đúng khay.",
                "health_status": "Đã tẩy cầu trùng và tiêm phòng đầy đủ", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 24, "category_id": 4, "name": "Bọ Ú Guinea Pig Lông Xoăn", "breed": "Guinea Pig",
                "age_months": 2, "gender": "MALE", "price": Decimal("450000.00"), "stock_quantity": 5,
                "description": "Bọ ú lông xoăn nhiều xoáy độc lạ, tiếng kêu 'wheek wheek' mừng chủ siêu ngọt ngào.",
                "health_status": "Ăn cỏ Timothy và rau củ khỏe mạnh", "is_vaccinated": True,
                "image_url": "https://images.unsplash.com/photo-1548767797-d8c844163c4c?auto=format&fit=crop&w=600&q=80",
            },
        ]

        for p_data in pets_data:
            existing_pet = Pet.query.filter_by(id=p_data["id"]).first()
            if not existing_pet:
                pet = Pet(
                    id=p_data["id"],
                    category_id=p_data["category_id"],
                    name=p_data["name"],
                    breed=p_data["breed"],
                    age_months=p_data["age_months"],
                    gender=p_data["gender"],
                    price=p_data["price"],
                    stock_quantity=p_data["stock_quantity"],
                    description=p_data["description"],
                    health_status=p_data["health_status"],
                    is_vaccinated=p_data["is_vaccinated"],
                    image_url=p_data["image_url"],
                    status="AVAILABLE",
                )
                db.session.add(pet)
            else:
                existing_pet.name = p_data["name"]
                existing_pet.breed = p_data["breed"]
                existing_pet.age_months = p_data["age_months"]
                existing_pet.gender = p_data["gender"]
                existing_pet.price = p_data["price"]
                existing_pet.stock_quantity = p_data["stock_quantity"]
                existing_pet.description = p_data["description"]
                existing_pet.health_status = p_data["health_status"]
                existing_pet.is_vaccinated = p_data["is_vaccinated"]
                existing_pet.image_url = p_data["image_url"]

        db.session.commit()
        logger.info("Pets catalog seeded successfully (24 pets).")

        # 4. Seed Product Categories (Pet Supplies)
        prod_categories_data = [
            {
                "id": 1, "name": "Thức Ăn & Hạt Dinh Dưỡng", "slug": "thuc-an-hat",
                "description": "Các loại hạt khô cao cấp, hạt dinh dưỡng cho cún và mèo mọi lứa tuổi.",
                "icon": "fa-bowl-food", "image_url": "https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 2, "name": "Pate & Thức Ăn Ướt", "slug": "pate-thuc-an-uot",
                "description": "Pate lon, súp thưởng, sốt dinh dưỡng thơm ngon bổ sung nước và protein.",
                "icon": "fa-fish", "image_url": "https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 3, "name": "Cát Vệ Sinh & Khay Chậu", "slug": "ve-sinh-khay-cat",
                "description": "Cát đậu nành, cát đất sét vón cục khử mùi và khay chậu vệ sinh chuyên dụng.",
                "icon": "fa-bath", "image_url": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 4, "name": "Đồ Chơi & Cây Cào Móng", "slug": "do-choi-cao-mong",
                "description": "Cat tree, trụ cào móng, bóng gặm sạch răng và đồ chơi vận động giải tỏa căng thẳng.",
                "icon": "fa-baseball", "image_url": "https://images.unsplash.com/photo-1545249390-6bdfa286032f?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 5, "name": "Chuồng Lồng & Đệm Nằm", "slug": "chuong-long-dem-nam",
                "description": "Lồng vận chuyển hàng không, chuồng sắt sơn tĩnh điện, đệm nằm êm ái.",
                "icon": "fa-house", "image_url": "https://images.unsplash.com/photo-1541599540903-216a46ca1dc0?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 6, "name": "Sữa Tắm & Chăm Sóc Y Tế", "slug": "sua-tam-y-te",
                "description": "Sữa tắm khử mùi mượt lông, gel dinh dưỡng, canxi và thuốc thú y an toàn.",
                "icon": "fa-soap", "image_url": "https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80",
            },
        ]

        for p_cat in prod_categories_data:
            existing = ProductCategory.query.filter_by(id=p_cat["id"]).first()
            if not existing:
                cat = ProductCategory(
                    id=p_cat["id"],
                    name=p_cat["name"],
                    slug=p_cat["slug"],
                    description=p_cat["description"],
                    icon=p_cat["icon"],
                    image_url=p_cat["image_url"],
                )
                db.session.add(cat)
            else:
                existing.name = p_cat["name"]
                existing.slug = p_cat["slug"]
                existing.description = p_cat["description"]
                existing.icon = p_cat["icon"]
                existing.image_url = p_cat["image_url"]

        db.session.commit()
        logger.info("Product Categories seeded successfully.")

        # 5. Seed 16 Pet Products
        products_data = [
            {
                "id": 1, "category_id": 1, "name": "Hạt Royal Canin Mini Adult Cho Chó Nhỏ 2kg",
                "brand": "Royal Canin", "price": Decimal("380000.00"), "stock_quantity": 25,
                "description": "Thức ăn hạt dinh dưỡng cho chó trưởng thành giống nhỏ dưới 10kg, hỗ trợ tiêu hóa và giúp lông bóng mượt.",
                "image_url": "https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 2, "category_id": 1, "name": "Hạt Royal Canin Indoor 27 Cho Mèo Trong Nhà 2kg",
                "brand": "Royal Canin", "price": Decimal("420000.00"), "stock_quantity": 20,
                "description": "Công thức giảm mùi hôi chất thải và kiểm soát búi lông cho mèo trưởng thành sống trong nhà.",
                "image_url": "https://images.unsplash.com/photo-1568640347023-a616a30bc3bd?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 3, "category_id": 1, "name": "Hạt Ganador Thịt Cừu & Gạo Cho Chó 3kg",
                "brand": "Ganador", "price": Decimal("220000.00"), "stock_quantity": 30,
                "description": "Cung cấp protein từ thịt cừu thật giúp phát triển cơ bắp và hệ miễn dịch chắc khỏe.",
                "image_url": "https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 4, "category_id": 1, "name": "Hạt Catsrang Cho Mèo Mọi Lứa Tuổi 5kg",
                "brand": "Catsrang", "price": Decimal("390000.00"), "stock_quantity": 18,
                "description": "Hạt cao cấp nhập khẩu Hàn Quốc, giàu taurine và vitamin giúp sáng mắt và mượt lông mèo.",
                "image_url": "https://images.unsplash.com/photo-1568640347023-a616a30bc3bd?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 5, "category_id": 2, "name": "Hộp 12 Gói Súp Thưởng Mèo Ciao Churu Nhật Bản",
                "brand": "Inaba Ciao", "price": Decimal("160000.00"), "stock_quantity": 40,
                "description": "Súp thưởng thơm ngon số 1 Nhật Bản vị cá ngừ và ức gà, kích thích vị giác và bổ sung nước cho mèo.",
                "image_url": "https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 6, "category_id": 2, "name": "Hộp 24 Lon Pate Cho Chó SmartHeart Vị Bò 400g",
                "brand": "SmartHeart", "price": Decimal("360000.00"), "stock_quantity": 15,
                "description": "Pate thịt bò tươi xay mềm thơm lừng, cung cấp dinh dưỡng cân bằng và canxi cho cún cưng.",
                "image_url": "https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 7, "category_id": 2, "name": "Pate Wanpy Tươi Cho Mèo Vị Cá Hồi 80g",
                "brand": "Wanpy", "price": Decimal("25000.00"), "stock_quantity": 60,
                "description": "Pate gói tươi giàu omega 3 và DHA, hỗ trợ phát triển trí não và tim mạch cho mèo con.",
                "image_url": "https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 8, "category_id": 3, "name": "Cát Đậu Nành Cature Khử Mùi Hút Ẩm 6L",
                "brand": "Cature", "price": Decimal("135000.00"), "stock_quantity": 35,
                "description": "Cát vệ sinh hữu cơ làm từ bã đậu phụ tự nhiên, vón cực nhanh, xả trực tiếp vào bồn cầu an toàn.",
                "image_url": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 9, "category_id": 3, "name": "Cát Vệ Sinh Nhật Bản Đất Sét Hương Táo 8L",
                "brand": "Japan Litter", "price": Decimal("85000.00"), "stock_quantity": 50,
                "description": "Cát bentonite thiên nhiên hạt tròn siêu thấm hút, hương táo dịu nhẹ khử sạch mùi khai.",
                "image_url": "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 10, "category_id": 4, "name": "Nhà Cây Cào Móng Cat Tree 3 Tầng Bọc Nhung",
                "brand": "Pet Hakai", "price": Decimal("650000.00"), "stock_quantity": 12,
                "description": "Tháp cào móng cao cấp 3 tầng kèm võng và chuông đồ chơi, trụ quấn dây thừng sisal bền chắc.",
                "image_url": "https://images.unsplash.com/photo-1545249390-6bdfa286032f?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 11, "category_id": 4, "name": "Bóng Đồ Chơi Gặm Sạch Răng Cho Cún",
                "brand": "KONG", "price": Decimal("65000.00"), "stock_quantity": 45,
                "description": "Chất liệu cao su non thiên nhiên siêu dai, rãnh răng cưa mát-xa nướu và làm sạch mảng bám.",
                "image_url": "https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 12, "category_id": 5, "name": "Đệm Nằm Tròn Lông Vũ Siêu Êm Size L",
                "brand": "Pet Dream", "price": Decimal("280000.00"), "stock_quantity": 20,
                "description": "Nệm tròn xù lông mịn bông siêu mềm mại, tạo cảm giác ấm cúng và giảm stress cho cún mèo.",
                "image_url": "https://images.unsplash.com/photo-1541599540903-216a46ca1dc0?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 13, "category_id": 5, "name": "Lồng Vận Chuyển Hàng Không Cửa Kim Loại Size M",
                "brand": "IRIS", "price": Decimal("450000.00"), "stock_quantity": 15,
                "description": "Lồng nhựa cứng chuyên dụng tiêu chuẩn IATA vận chuyển thú cưng bằng xe hơi và máy bay an toàn.",
                "image_url": "https://images.unsplash.com/photo-1541599540903-216a46ca1dc0?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 14, "category_id": 6, "name": "Sữa Tắm Khử Mùi Dưỡng Lông SOS Xanh Dương 530ml",
                "brand": "SOS", "price": Decimal("120000.00"), "stock_quantity": 30,
                "description": "Sữa tắm chuyên biệt cho lông trắng và mềm mượt, lưu hương nước hoa quý phái thơm lâu đến 10 ngày.",
                "image_url": "https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 15, "category_id": 6, "name": "Dây Dắt Kèm Yếm Tự Động Co Giãn 5m",
                "brand": "Flexi", "price": Decimal("175000.00"), "stock_quantity": 25,
                "description": "Dây dắt cuộn tự động có khóa phanh hãm an toàn, chịu lực kéo đến 25kg, tiện lợi khi dạo phố.",
                "image_url": "https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80",
            },
            {
                "id": 16, "category_id": 6, "name": "Gel Dinh Dưỡng Bổ Sung NUTRIPLUS GEL 120g",
                "brand": "Virbac", "price": Decimal("195000.00"), "stock_quantity": 25,
                "description": "Gel năng lượng cao cung cấp vitamin và khoáng chất thiết yếu cho thú cưng biếng ăn, sau phẫu thuật.",
                "image_url": "https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80",
            },
        ]

        for p_info in products_data:
            existing = Product.query.filter_by(id=p_info["id"]).first()
            if not existing:
                prod = Product(
                    id=p_info["id"],
                    category_id=p_info["category_id"],
                    name=p_info["name"],
                    brand=p_info["brand"],
                    price=p_info["price"],
                    stock_quantity=p_info["stock_quantity"],
                    description=p_info["description"],
                    image_url=p_info["image_url"],
                    status="AVAILABLE",
                )
                db.session.add(prod)
            else:
                existing.name = p_info["name"]
                existing.brand = p_info["brand"]
                existing.price = p_info["price"]
                existing.stock_quantity = p_info["stock_quantity"]
                existing.description = p_info["description"]
                existing.image_url = p_info["image_url"]

        db.session.commit()
        logger.info("Products catalog seeded successfully (16 products).")
        logger.info("Database seeding completed successfully!")
        return True


if __name__ == "__main__":
    success = seed_database()
    sys.exit(0 if success else 1)
