-- ============================================================================
-- PET STORE E-COMMERCE DATABASE SCHEMA (MySQL 8.x / MariaDB XAMPP Compatible)
-- Character Set: utf8mb4, Collation: utf8mb4_unicode_ci
-- ============================================================================

CREATE DATABASE IF NOT EXISTS `pet_store_db` 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE `pet_store_db`;

-- 1. BẢNG USERS (Người dùng, Khách hàng, Quản trị viên)
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `email` VARCHAR(100) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `phone` VARCHAR(20) DEFAULT NULL,
    `address` VARCHAR(255) DEFAULT NULL,
    `role` ENUM('CUSTOMER', 'MANAGER', 'ADMIN') NOT NULL DEFAULT 'CUSTOMER',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_users_username` (`username`),
    INDEX `idx_users_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. BẢNG CATEGORIES (Danh mục thú cưng sống)
CREATE TABLE IF NOT EXISTS `categories` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `slug` VARCHAR(100) NOT NULL UNIQUE,
    `description` TEXT DEFAULT NULL,
    `icon` VARCHAR(50) DEFAULT 'fa-paw',
    `image_url` VARCHAR(500) DEFAULT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. BẢNG PETS (Thông tin thú cưng)
CREATE TABLE IF NOT EXISTS `pets` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `category_id` INT NOT NULL,
    `name` VARCHAR(100) NOT NULL,
    `breed` VARCHAR(100) NOT NULL,
    `age_months` INT NOT NULL DEFAULT 1,
    `gender` ENUM('MALE', 'FEMALE') NOT NULL DEFAULT 'MALE',
    `price` DECIMAL(12, 2) NOT NULL,
    `stock_quantity` INT NOT NULL DEFAULT 1,
    `description` TEXT DEFAULT NULL,
    `health_status` VARCHAR(255) DEFAULT 'Đã tiêm phòng đầy đủ, sức khỏe tốt',
    `is_vaccinated` BOOLEAN NOT NULL DEFAULT TRUE,
    `image_url` VARCHAR(500) DEFAULT NULL,
    `status` ENUM('AVAILABLE', 'SOLD_OUT', 'HIDDEN') NOT NULL DEFAULT 'AVAILABLE',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`category_id`) REFERENCES `categories`(`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX `idx_pets_category` (`category_id`),
    INDEX `idx_pets_status` (`status`),
    INDEX `idx_pets_price` (`price`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. BẢNG PRODUCT_CATEGORIES (Danh mục sản phẩm & phụ kiện thú cưng)
CREATE TABLE IF NOT EXISTS `product_categories` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `slug` VARCHAR(100) NOT NULL UNIQUE,
    `description` TEXT DEFAULT NULL,
    `icon` VARCHAR(50) DEFAULT 'fa-box',
    `image_url` VARCHAR(500) DEFAULT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. BẢNG PRODUCTS (Sản phẩm & Phụ kiện thú cưng)
CREATE TABLE IF NOT EXISTS `products` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `category_id` INT NOT NULL,
    `name` VARCHAR(150) NOT NULL,
    `brand` VARCHAR(100) NOT NULL DEFAULT 'Pet Hakai',
    `price` DECIMAL(12, 2) NOT NULL,
    `stock_quantity` INT NOT NULL DEFAULT 10,
    `description` TEXT DEFAULT NULL,
    `image_url` VARCHAR(500) DEFAULT NULL,
    `status` ENUM('AVAILABLE', 'SOLD_OUT', 'HIDDEN') NOT NULL DEFAULT 'AVAILABLE',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`category_id`) REFERENCES `product_categories`(`id`) ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX `idx_products_category` (`category_id`),
    INDEX `idx_products_status` (`status`),
    INDEX `idx_products_price` (`price`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. BẢNG ORDERS (Đơn đặt hàng)
CREATE TABLE IF NOT EXISTS `orders` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `order_code` VARCHAR(32) NOT NULL UNIQUE,
    `user_id` INT DEFAULT NULL,
    `recipient_name` VARCHAR(100) NOT NULL,
    `recipient_phone` VARCHAR(20) NOT NULL,
    `shipping_address` VARCHAR(255) NOT NULL,
    `subtotal` DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    `shipping_fee` DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    `total_amount` DECIMAL(12, 2) NOT NULL,
    `payment_method` ENUM('COD', 'BANKING') NOT NULL DEFAULT 'COD',
    `payment_status` ENUM('PENDING', 'PAID', 'FAILED') NOT NULL DEFAULT 'PENDING',
    `order_status` ENUM('PENDING', 'PROCESSING', 'SHIPPED', 'DELIVERED', 'CANCELLED') NOT NULL DEFAULT 'PENDING',
    `notes` TEXT DEFAULT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX `idx_orders_user` (`user_id`),
    INDEX `idx_orders_status` (`order_status`),
    INDEX `idx_orders_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. BẢNG ORDER_ITEMS (Chi tiết mặt hàng trong đơn)
CREATE TABLE IF NOT EXISTS `order_items` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `order_id` INT NOT NULL,
    `pet_id` INT DEFAULT NULL,
    `pet_name` VARCHAR(150) NOT NULL,
    `unit_price` DECIMAL(12, 2) NOT NULL,
    `quantity` INT NOT NULL DEFAULT 1,
    `subtotal` DECIMAL(12, 2) NOT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`order_id`) REFERENCES `orders`(`id`) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (`pet_id`) REFERENCES `pets`(`id`) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX `idx_order_items_order` (`order_id`),
    INDEX `idx_order_items_pet` (`pet_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- DỮ LIỆU KHỞI TẠO BAN ĐẦU (SEED DATA)
-- ============================================================================

-- Thêm Categories Thú Cưng
INSERT INTO `categories` (`id`, `name`, `slug`, `description`, `icon`, `image_url`) VALUES
(1, 'Chó Cảnh', 'cho-canh', 'Các giống chó cảnh thuần chủng, thông minh, trung thành', 'fa-dog', 'https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80'),
(2, 'Mèo Cảnh', 'meo-canh', 'Các giống mèo cảnh đáng yêu, quấn chủ, dễ thương', 'fa-cat', 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80'),
(3, 'Chim Cảnh', 'chim-canh', 'Các loài chim cảnh hót hay, màu lông rực rỡ', 'fa-dove', 'https://images.unsplash.com/photo-1552728089-57bdde30beb3?auto=format&fit=crop&w=600&q=80'),
(4, 'Thú Nhỏ (Hamster & Thỏ)', 'thu-nho', 'Hamster, thỏ kiểng, bọ ú nhỏ nhắn, dễ nuôi', 'fa-paw', 'https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?auto=format&fit=crop&w=600&q=80')
ON DUPLICATE KEY UPDATE `name` = VALUES(`name`), `image_url` = VALUES(`image_url`), `icon` = VALUES(`icon`);

-- Thêm Users mẫu (Mật khẩu mặc định '123456')
INSERT INTO `users` (`id`, `username`, `email`, `password_hash`, `full_name`, `phone`, `address`, `role`) VALUES
(1, 'admin', 'admin@pethakai.com', 'scrypt:32768:8:1$XiQ7nzPbf0x0SA1n$f8302d72aa3212663bbbe6cf73aa7495206b17192622e3975401b5b94965871fcffae8db05d323a1f51f04c85b4845ec8d032ec0a5ac0ff4c994bf750f87e6d6', 'Quản Trị Viên', '0901234567', 'Hà Nội, Việt Nam', 'ADMIN'),
(2, 'customer', 'customer@gmail.com', 'scrypt:32768:8:1$XiQ7nzPbf0x0SA1n$f8302d72aa3212663bbbe6cf73aa7495206b17192622e3975401b5b94965871fcffae8db05d323a1f51f04c85b4845ec8d032ec0a5ac0ff4c994bf750f87e6d6', 'Nguyễn Văn Khách', '0987654321', 'Số 123 Đường Cầu Giấy, Hà Nội', 'CUSTOMER'),
(3, 'manager', 'manager@pethakai.com', 'scrypt:32768:8:1$XiQ7nzPbf0x0SA1n$f8302d72aa3212663bbbe6cf73aa7495206b17192622e3975401b5b94965871fcffae8db05d323a1f51f04c85b4845ec8d032ec0a5ac0ff4c994bf750f87e6d6', 'Quản Lý Cửa Hàng', '0862140010', 'Số 456 Đường Kim Mã, Ba Đình, Hà Nội', 'MANAGER'),
(4, 'linhdtt', 'linhdtt@gmail.com', 'scrypt:32768:8:1$XiQ7nzPbf0x0SA1n$f8302d72aa3212663bbbe6cf73aa7495206b17192622e3975401b5b94965871fcffae8db05d323a1f51f04c85b4845ec8d032ec0a5ac0ff4c994bf750f87e6d6', 'Đỗ Thị Thùy Linh', '0912345678', 'Số 88 Phố Vọng, Hai Bà Trưng, Hà Nội', 'CUSTOMER')
ON DUPLICATE KEY UPDATE `password_hash` = VALUES(`password_hash`), `full_name` = VALUES(`full_name`);

-- Thêm 24 Thú Cưng Đa Dạng
INSERT INTO `pets` (`id`, `category_id`, `name`, `breed`, `age_months`, `gender`, `price`, `stock_quantity`, `description`, `health_status`, `is_vaccinated`, `image_url`, `status`) VALUES
(1, 1, 'Cún Poodle Tiny Nâu Đỏ', 'Poodle', 2, 'MALE', 4500000.00, 3, 'Bé Poodle Tiny nâu đỏ lông xoăn bồng bềnh, tính cách thông minh, nhanh nhẹn, đã ăn được hạt ngâm mềm.', 'Đã tiêm 2 mũi vaccine 7 bệnh, tẩy giun 2 lần', TRUE, 'https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(2, 1, 'Golden Retriever Thuần Chủng', 'Golden Retriever', 3, 'MALE', 7800000.00, 2, 'Bé Golden lông vàng óng ả, khung xương to chắc khỏe, cực kỳ thân thiện và quấn người.', 'Đã tiêm 2 mũi vaccine, có sổ theo dõi sức khỏe và gắn microchip', TRUE, 'https://images.unsplash.com/photo-1552053831-71594a27632d?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(3, 1, 'Corgi Pembroke Mông Trái Tim', 'Corgi', 2, 'FEMALE', 9500000.00, 2, 'Bé Corgi chân ngắn mông to trái tim siêu đáng yêu, màu vàng trắng chuẩn tỉ lệ, năng động.', 'Đã tiêm 2 mũi vaccine 7 bệnh, sức khỏe tốt', TRUE, 'https://images.unsplash.com/photo-1612536057832-2ff7ead58194?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(4, 1, 'Husky Siberian Mắt Xanh', 'Husky', 3, 'MALE', 8200000.00, 2, 'Husky xám trắng chuẩn form, đôi mắt xanh biếc hút hồn, tính cách vui vẻ, tăng động.', 'Đã tiêm 2 mũi phòng bệnh và sổ giun định kỳ', TRUE, 'https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(5, 1, 'Phốc Sóc Pomeranian Trắng', 'Pomeranian', 2, 'FEMALE', 6800000.00, 3, 'Pomeranian mặt gấu lông xù trắng muốt như cục bông gòn, lanh lợi, quấn chủ số một.', 'Tiêm 2 mũi vaccine 5 bệnh, ăn uống khỏe mạnh', TRUE, 'https://images.unsplash.com/photo-1587402092301-725e37c70fd8?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(6, 1, 'Shiba Inu Mặt Cười Nhật Bản', 'Shiba Inu', 3, 'MALE', 14000000.00, 2, 'Shiba Inu vàng chuẩn Nhật Bản, gương mặt biết cười, đuôi cuộn tròn, gia phả bố mẹ rõ ràng.', 'Đã tiêm 2 mũi vaccine 7 bệnh, tẩy giun, gắn microchip', TRUE, 'https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(7, 1, 'Samoyed Tuyết Trắng Hoàng Tử', 'Samoyed', 3, 'FEMALE', 11500000.00, 2, 'Nàng công chúa Samoyed lông kép dày trắng tuyết, nụ cười Samoyed đặc trưng, ngoan ngoãn.', 'Đã tiêm phòng 2 mũi, bảo hành sức khỏe 15 ngày', TRUE, 'https://images.unsplash.com/photo-1529429617124-95b109e86bb8?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(8, 1, 'Beagle Đốm Tai Dài Thông Minh', 'Beagle', 2, 'MALE', 5200000.00, 3, 'Beagle tam thể tai dài cụp, tính cách năng động, khứu giác siêu nhạy, rất thích chơi cùng trẻ nhỏ.', 'Đã tiêm 2 mũi vaccine và tẩy giun định kỳ', TRUE, 'https://images.unsplash.com/photo-1505628346881-b72b27e84530?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(9, 1, 'Pug Mặt Xệ Dễ Thương', 'Pug', 2, 'FEMALE', 4800000.00, 2, 'Bé Pug mặt xệ màu fawn ngộ nghĩnh, mắt to tròn long lanh, háu ăn, thích nằm cạnh chủ.', 'Đã tiêm 2 mũi, ăn hạt và pate tốt', TRUE, 'https://images.unsplash.com/photo-1517849845537-4d257902454a?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(10, 2, 'Mèo Anh Lông Ngắn Bicolor', 'British Shorthair', 3, 'MALE', 6200000.00, 4, 'Mèo Aln màu Bicolor (Xám xanh - Trắng) má bánh bao núng nính, lông dày dặn mượt mà.', 'Đã tiêm 2 mũi vaccine 4 bệnh cho mèo, đã biết dùng thau cát', TRUE, 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(11, 2, 'Mèo Ragdoll Thuần Chủng', 'Ragdoll', 4, 'FEMALE', 12000000.00, 2, 'Tiểu thư Ragdoll mắt xanh biển thẳm, lông mềm như lụa, tính tình hiền lành như cún con.', 'Đã tiêm đủ 3 mũi vaccine và tiêm phòng dại', TRUE, 'https://images.unsplash.com/photo-1533738363-b7f9aef128ce?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(12, 2, 'Mèo Ba Tư Lông Dài Trắng Tuyết', 'Persian', 3, 'FEMALE', 5500000.00, 2, 'Mèo Ba Tư mặt tịt lông dài quý tộc, bộ lông trắng muốt kiêu sa, điềm đạm, thích được vuốt ve.', 'Đã tiêm 2 mũi vaccine, lông móng sạch sẽ', TRUE, 'https://images.unsplash.com/photo-1518791841217-8f162f1e1131?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(13, 2, 'Mèo Tai Cụp Scottish Fold', 'Scottish Fold', 2, 'MALE', 7500000.00, 3, 'Bé Scottish Fold tai cụp sát đầu, mặt tròn xoe như quả bóng, màu lông tabby cực đẹp.', 'Đã tiêm 2 mũi vaccine, xương khớp phát triển chuẩn', TRUE, 'https://images.unsplash.com/photo-1573865526739-10659fec78a5?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(14, 2, 'Mèo Munchkin Chân Ngắn', 'Munchkin', 3, 'FEMALE', 9000000.00, 2, 'Munchkin chân ngắn lũn cũn, dáng đi lon ton đáng yêu vô đối, thích chạy nhảy và quấn chân chủ.', 'Đã tiêm 2 mũi vaccine 4 bệnh, ăn hạt tốt', TRUE, 'https://images.unsplash.com/photo-1548802673-380ab8ebc7b7?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(15, 2, 'Mèo Anh Lông Dài Xám Khói', 'British Longhair', 3, 'MALE', 6500000.00, 2, 'Mèo Ald xám khói bồng bềnh, đuôi xù như chổi lông gà, mắt màu hổ phách sang trọng.', 'Đã tiêm phòng đầy đủ, sức khỏe tuyệt hảo', TRUE, 'https://images.unsplash.com/photo-1561948955-570b270e7c36?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(16, 2, 'Mèo Xiêm Thái Mắt Xanh', 'Siamese', 2, 'FEMALE', 4200000.00, 3, 'Mèo Xiêm thuần chủng lông ngắn mượt, các điểm màu chocolate ở tai và mặt, mắt xanh lấp lánh.', 'Đã tiêm 2 mũi vaccine, nhanh nhẹn, thông minh', TRUE, 'https://images.unsplash.com/photo-1513360309081-38f0762daed1?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(17, 3, 'Vẹt Sun Conure Ngực Vàng', 'Sun Conure', 4, 'MALE', 3200000.00, 3, 'Vẹt Sun Conure sắc màu cam vàng rực rỡ, đã thuần người, biết đứng tay và huýt sáo theo nhạc.', 'Lông mượt, xét nghiệm bệnh chim cảnh âm tính', TRUE, 'https://images.unsplash.com/photo-1552728089-57bdde30beb3?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(18, 3, 'Vẹt Cockatiel Má Hồng', 'Cockatiel', 3, 'FEMALE', 1800000.00, 4, 'Vẹt Mã Lai má hồng đáng yêu, mào dựng thông minh, thân thiện, dễ tập nói tiếng người.', 'Khỏe mạnh, ăn hạt kê và hạt ngũ cốc tốt', TRUE, 'https://images.unsplash.com/photo-1618336753974-aae8e04506aa?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(19, 3, 'Chim Yến Phụng Đa Sắc', 'Budgerigar', 2, 'MALE', 350000.00, 8, 'Yến Phụng nhiều màu sắc sặc sỡ (xanh dương, vàng chanh), dễ nuôi, hót líu lo suốt ngày.', 'Chim tơ khỏe mạnh, lông cánh đều đẹp', TRUE, 'https://images.unsplash.com/photo-1522858547137-f1dcec554f55?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(20, 3, 'Chim Chào Mào Hót Đấu Huế', 'Chào Mào', 6, 'MALE', 1500000.00, 2, 'Chào mào gốc Huế bổi lỡ mào cao, yếm khít, giọng hót 6-7 âm vang rền, siêng hót.', 'Đã vào cám cứng, phân đẹp, sung chim', TRUE, 'https://images.unsplash.com/photo-1444464666168-49d633b86797?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(21, 4, 'Hamster Winter White Bông Tuyết', 'Winter White', 1, 'MALE', 150000.00, 12, 'Hamster Winter White lông trắng muốt như bông tuyết, hiền lành, không cắn tay khi bế.', 'Lông mượt, mắt sáng, ăn hạt ngũ cốc khỏe', TRUE, 'https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(22, 4, 'Hamster Bear Vàng Đồng Béo Múp', 'Syrian Hamster', 2, 'FEMALE', 180000.00, 10, 'Hamster Bear kích thước lớn mũm mĩm, màu vàng đồng sang trọng, thích ôm ấp và tích trữ đồ ăn.', 'Khỏe mạnh, vận động chạy bánh xe tốt', TRUE, 'https://images.unsplash.com/photo-1425082661705-1834bfd09dca?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(23, 4, 'Thỏ Minilop Tai Cụp Hà Lan', 'Holland Lop', 2, 'FEMALE', 850000.00, 4, 'Thỏ Minilop tai cụp sát má, lông nhung mềm mịn như gấu bông, đã biết đi vệ sinh đúng khay.', 'Đã tẩy cầu trùng và tiêm phòng đầy đủ', TRUE, 'https://images.unsplash.com/photo-1585110396000-c9ffd4e4b308?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(24, 4, 'Bọ Ú Guinea Pig Lông Xoăn', 'Guinea Pig', 2, 'MALE', 450000.00, 5, 'Bọ ú lông xoăn nhiều xoáy độc lạ, tiếng kêu wheek mừng chủ siêu ngọt ngào.', 'Ăn cỏ Timothy và rau củ khỏe mạnh', TRUE, 'https://images.unsplash.com/photo-1548767797-d8c844163c4c?auto=format&fit=crop&w=600&q=80', 'AVAILABLE')
ON DUPLICATE KEY UPDATE `name` = VALUES(`name`), `price` = VALUES(`price`), `stock_quantity` = VALUES(`stock_quantity`), `image_url` = VALUES(`image_url`);

-- Thêm Danh Mục Sản Phẩm Cho Thú Cưng
INSERT INTO `product_categories` (`id`, `name`, `slug`, `description`, `icon`, `image_url`) VALUES
(1, 'Thức Ăn & Hạt Dinh Dưỡng', 'thuc-an-hat', 'Hạt khô cao cấp, hạt dinh dưỡng cho chó mèo', 'fa-bowl-food', 'https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80'),
(2, 'Pate & Thức Ăn Ướt', 'pate-thuc-an-uot', 'Pate lon, súp thưởng, sốt thịt tươi', 'fa-fish', 'https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80'),
(3, 'Cát Vệ Sinh & Khay Chậu', 've-sinh-khay-cat', 'Cát đậu nành, cát bentonite vón cục khử mùi', 'fa-bath', 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80'),
(4, 'Đồ Chơi & Cây Cào Móng', 'do-choi-cao-mong', 'Cat tree, trụ cào móng, bóng gặm sạch răng', 'fa-baseball', 'https://images.unsplash.com/photo-1545249390-6bdfa286032f?auto=format&fit=crop&w=600&q=80'),
(5, 'Chuồng Lồng & Đệm Nằm', 'chuong-long-dem-nam', 'Lồng vận chuyển, chuồng sắt, đệm nằm êm ái', 'fa-house', 'https://images.unsplash.com/photo-1541599540903-216a46ca1dc0?auto=format&fit=crop&w=600&q=80'),
(6, 'Sữa Tắm & Chăm Sóc Y Tế', 'sua-tam-y-te', 'Sữa tắm khử mùi, gel dinh dưỡng, thuốc thú y', 'fa-soap', 'https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80')
ON DUPLICATE KEY UPDATE `name` = VALUES(`name`), `image_url` = VALUES(`image_url`), `icon` = VALUES(`icon`);

-- Thêm 16 Sản Phẩm & Phụ Kiện Mẫu
INSERT INTO `products` (`id`, `category_id`, `name`, `brand`, `price`, `stock_quantity`, `description`, `image_url`, `status`) VALUES
(1, 1, 'Hạt Royal Canin Mini Adult Cho Chó Nhỏ 2kg', 'Royal Canin', 380000.00, 25, 'Thức ăn hạt dinh dưỡng cho chó trưởng thành giống nhỏ dưới 10kg, hỗ trợ tiêu hóa và giúp lông bóng mượt.', 'https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(2, 1, 'Hạt Royal Canin Indoor 27 Cho Mèo Trong Nhà 2kg', 'Royal Canin', 420000.00, 20, 'Công thức giảm mùi hôi chất thải và kiểm soát búi lông cho mèo trưởng thành sống trong nhà.', 'https://images.unsplash.com/photo-1568640347023-a616a30bc3bd?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(3, 1, 'Hạt Ganador Thịt Cừu & Gạo Cho Chó 3kg', 'Ganador', 220000.00, 30, 'Cung cấp protein từ thịt cừu thật giúp phát triển cơ bắp và hệ miễn dịch chắc khỏe.', 'https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(4, 1, 'Hạt Catsrang Cho Mèo Mọi Lứa Tuổi 5kg', 'Catsrang', 390000.00, 18, 'Hạt cao cấp nhập khẩu Hàn Quốc, giàu taurine và vitamin giúp sáng mắt và mượt lông mèo.', 'https://images.unsplash.com/photo-1568640347023-a616a30bc3bd?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(5, 2, 'Hộp 12 Gói Súp Thưởng Mèo Ciao Churu Nhật Bản', 'Inaba Ciao', 160000.00, 40, 'Súp thưởng thơm ngon số 1 Nhật Bản vị cá ngừ và ức gà, kích thích vị giác và bổ sung nước cho mèo.', 'https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(6, 2, 'Hộp 24 Lon Pate Cho Chó SmartHeart Vị Bò 400g', 'SmartHeart', 360000.00, 15, 'Pate thịt bò tươi xay mềm thơm lừng, cung cấp dinh dưỡng cân bằng và canxi cho cún cưng.', 'https://images.unsplash.com/photo-1589924691995-400dc9ecc119?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(7, 2, 'Pate Wanpy Tươi Cho Mèo Vị Cá Hồi 80g', 'Wanpy', 25000.00, 60, 'Pate gói tươi giàu omega 3 và DHA, hỗ trợ phát triển trí não và tim mạch cho mèo con.', 'https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(8, 3, 'Cát Đậu Nành Cature Khử Mùi Hút Ẩm 6L', 'Cature', 135000.00, 35, 'Cát vệ sinh hữu cơ làm từ bã đậu phụ tự nhiên, vón cực nhanh, xả trực tiếp vào bồn cầu an toàn.', 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(9, 3, 'Cát Vệ Sinh Nhật Bản Đất Sét Hương Táo 8L', 'Japan Litter', 85000.00, 50, 'Cát bentonite thiên nhiên hạt tròn siêu thấm hút, hương táo dịu nhẹ khử sạch mùi khai.', 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(10, 4, 'Nhà Cây Cào Móng Cat Tree 3 Tầng Bọc Nhung', 'Pet Hakai', 650000.00, 12, 'Tháp cào móng cao cấp 3 tầng kèm võng và chuông đồ chơi, trụ quấn dây thừng sisal bền chắc.', 'https://images.unsplash.com/photo-1545249390-6bdfa286032f?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(11, 4, 'Bóng Đồ Chơi Gặm Sạch Răng Cho Cún', 'KONG', 65000.00, 45, 'Chất liệu cao su non thiên nhiên siêu dai, rãnh răng cưa mát-xa nướu và làm sạch mảng bám.', 'https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(12, 5, 'Đệm Nằm Tròn Lông Vũ Siêu Êm Size L', 'Pet Dream', 280000.00, 20, 'Nệm tròn xù lông mịn bông siêu mềm mại, tạo cảm giác ấm cúng và giảm stress cho cún mèo.', 'https://images.unsplash.com/photo-1541599540903-216a46ca1dc0?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(13, 5, 'Lồng Vận Chuyển Hàng Không Cửa Kim Loại Size M', 'IRIS', 450000.00, 15, 'Lồng nhựa cứng chuyên dụng tiêu chuẩn IATA vận chuyển thú cưng bằng xe hơi và máy bay an toàn.', 'https://images.unsplash.com/photo-1541599540903-216a46ca1dc0?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(14, 6, 'Sữa Tắm Khử Mùi Dưỡng Lông SOS Xanh Dương 530ml', 'SOS', 120000.00, 30, 'Sữa tắm chuyên biệt cho lông trắng và mềm mượt, lưu hương nước hoa quý phái thơm lâu đến 10 ngày.', 'https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(15, 6, 'Dây Dắt Kèm Yếm Tự Động Co Giãn 5m', 'Flexi', 175000.00, 25, 'Dây dắt cuộn tự động có khóa phanh hãm an toàn, chịu lực kéo đến 25kg, tiện lợi khi dạo phố.', 'https://images.unsplash.com/photo-1543466835-00a7907e9de1?auto=format&fit=crop&w=600&q=80', 'AVAILABLE'),
(16, 6, 'Gel Dinh Dưỡng Bổ Sung NUTRIPLUS GEL 120g', 'Virbac', 195000.00, 25, 'Gel năng lượng cao cung cấp vitamin và khoáng chất thiết yếu cho thú cưng biếng ăn, sau phẫu thuật.', 'https://images.unsplash.com/photo-1583337130417-3346a1be7dee?auto=format&fit=crop&w=600&q=80', 'AVAILABLE')
ON DUPLICATE KEY UPDATE `name` = VALUES(`name`), `price` = VALUES(`price`), `stock_quantity` = VALUES(`stock_quantity`), `image_url` = VALUES(`image_url`);
