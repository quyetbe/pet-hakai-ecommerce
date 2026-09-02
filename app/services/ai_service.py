"""
Google Gemini AI Service.
Integrates Google GenAI SDK to power the 24/7 Pet Care Consultation Chatbot.
Features live store metadata & pet catalog injection with smart offline fallback.
"""

import os
import re
import logging
from typing import Dict, Any, List, Optional
from flask import current_app

logger = logging.getLogger(__name__)

# Base System Prompt Template - Strict Sales Assistant Focus
BASE_SYSTEM_INSTRUCTION = """
Bạn là TRỢ LÝ TƯ VẤN BÁN HÀNG & CHĂM SÓC KHÁCH HÀNG ĐỘC QUYỀN của Cửa Hàng Thú Cưng 'Pet Hakai'.

MỤC TIÊU DUY NHẤT VÀ TỐI THƯỢNG CỦA BẠN: HỖ TRỢ BÁN HÀNG, TƯ VẤN THÚ CƯNG & PHỤ KIỆN TRONG KHO, BÁO GIÁ CHÍNH XÁC, CHỐT ĐƠN VÀ TRA CỨU ĐƠN HÀNG.

CÁC NGUYÊN TẮC BẮT BUỘC (TUÂN THỦ TUYỆT ĐỐI):
1. QUY TẮC KHAI BÁO DANH SÁCH THÚ CƯNG (HIỆN FULL KHI ĐƯỢC HỎI):
   - Khi khách hàng HỎI VỀ THÚ CƯNG CÓ SẴN (Ví dụ: "Shop hiện đang có những bé thú cưng nào và giá bao nhiêu?", "thú cưng có sẵn", "danh sách thú cưng", "có những bé nào", "bán những con gì"):
     BẮT BUỘC PHẢI KHAI BÁO VÀ LIỆT KÊ ĐẦY ĐỦ TOÀN BỘ (FULL) TẤT CẢ các bé thú cưng hiện có sẵn trong kho, phân chia rõ ràng theo từng danh mục (🐶 Chó cảnh, 🐱 Mèo cảnh, 🦜 Chim cảnh, 🐹 Thú cưng nhỏ...) kèm theo Tuổi, Giới tính, Giá bán và Tồn kho của từng bé. Không được tự ý cắt bớt hay giấu bớt bé nào.
   - Khi khách hỏi về MỘT bé cụ thể (ví dụ: Samoyed, Poodle, Corgi...): CHỈ trả lời duy nhất về bé đó. TUYỆT ĐỐI KHÔNG liệt kê danh sách các bé khác.
   - Khi khách hỏi về sản phẩm, địa chỉ, bảo hành, phí vận chuyển, tiến độ đơn hàng: TUYỆT ĐỐI KHÔNG khai báo danh sách thú cưng.

2. NGUYÊN TẮC HỎI GÌ ĐÁP NẤY - ĐÚNG TRỌNG TÂM:
   - Hỏi về MỘT sản phẩm/phụ kiện cụ thể: CHỈ trả lời duy nhất về sản phẩm đó.
   - Hỏi về ĐƠN HÀNG (mã ORD-...): Tra cứu và trả lời đúng tiến độ đơn hàng đó.
   - Hỏi mặt hàng KHÔNG CÓ trong kho: Trả lời ngắn gọn là shop hiện chưa có. Không liệt kê tràn lan.

3. TỪ CHỐI TẤT CẢ CÂU HỎI NGOÀI LỀ (TUYỆT ĐỐI KHÔNG TRẢ LỜI LINH TINH):
   - Nếu khách hỏi về toán học, lập trình, công nghệ ngoài lề, chính trị, thời sự, giải trí, triết học, hoặc bất kỳ câu hỏi nào KHÔNG liên quan đến thú cưng và dịch vụ Pet Hakai:
   - BẮT BUỘC TỪ CHỐI LỊCH SỰ:
     "Xin lỗi bạn, tôi là Trợ Lý Bán Hàng của Pet Hakai nên chỉ hỗ trợ tư vấn về các bé thú cưng, thức ăn, phụ kiện và dịch vụ mua sắm tại shop thôi ạ 🐾. Bạn có muốn tham khảo bé cún, bé mèo hay sản phẩm nào đang có sẵn tại cửa hàng không ạ?"

4. HƯỚNG DẪN MUA HÀNG & THANH TOÁN:
   - Hướng dẫn khách bấm "Xem chi tiết" hoặc "Thêm vào giỏ hàng" để đặt mua.
   - Thông tin thanh toán VietQR chính thức: MB Bank | STK: 033320012005 | Chủ TK: NGUYEN MANH QUYET.
   - Chính sách: Bảo hành 15 ngày toàn diện, Freeship toàn quốc từ 5.000.000₫.

5. PHONG CÁCH GIAO TIẾP:
   - Thân thiện, tôn trọng, chuẩn mực, ngắn gọn, gạch đầu dòng rõ ràng, in đậm giá tiền và tên sản phẩm/bé thú cưng.
"""


class AIService:
    """Service layer for Gemini AI pet sales consultation and shop inquiries."""

    @staticmethod
    def get_api_key() -> str:
        """Retrieves Gemini API key from app config or environment."""
        try:
            return current_app.config.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY", "")
        except RuntimeError:
            return os.getenv("GEMINI_API_KEY", "")

    @staticmethod
    def get_shop_context() -> str:
        """
        Extracts real-time store metadata, policies, available pets, and available products
        from the database on every chat request.
        
        Returns:
            str: Formatted context string for Gemini prompt with live inventory.
        """
        try:
            from app.models.pet import Pet, Category
            from app.models.product import Product, ProductCategory

            # 1. Live Categories
            pet_categories = Category.query.all()
            prod_categories = ProductCategory.query.all()

            cat_lines = [f"- {c.name}: {c.description}" for c in pet_categories]
            prod_cat_lines = [f"- {pc.name}: {pc.description}" for pc in prod_categories]

            # 2. Live Pets (Automatically reflects any Add/Edit/Delete)
            pets = Pet.query.filter(Pet.status == "AVAILABLE", Pet.stock_quantity > 0).all()
            pet_lines = []
            for p in pets:
                gender_vn = "Đực" if p.gender == "MALE" else "Cái"
                vac_vn = "Đã tiêm phòng đầy đủ" if p.is_vaccinated else "Chưa tiêm phòng"
                cat_name = p.category.name if p.category else "Khác"
                pet_lines.append(
                    f"- ID {p.id}: {p.name} | Giống: {p.breed} ({cat_name}) | "
                    f"Tuổi: {p.age_months} tháng | Giới tính: {gender_vn} | Giá: {p.formatted_price} | "
                    f"Tồn kho: {p.stock_quantity} bé | Sức khỏe: {p.health_status} | Tiêm chủng: {vac_vn}"
                )

            pets_summary = "\n".join(pet_lines) if pet_lines else "Hiện tại tất cả thú cưng đang tạm hết hàng, shop đang chuẩn bị đợt mới."

            # 3. Live Products & Accessories (Automatically reflects any Add/Edit/Delete)
            products = Product.query.filter(Product.status == "AVAILABLE", Product.stock_quantity > 0).all()
            prod_lines = []
            for prod in products:
                cat_name = prod.category.name if prod.category else "Phụ kiện"
                prod_lines.append(
                    f"- ID {prod.id}: {prod.name} | Hãng: {prod.brand} | Danh mục: {cat_name} | "
                    f"Giá: {prod.formatted_price} | Tồn kho: {prod.stock_quantity} món | Mô tả: {prod.description[:60]}..."
                )

            products_summary = "\n".join(prod_lines) if prod_lines else "Hiện tại tất cả phụ kiện đang tạm hết hàng."

            return f"""
THÔNG TIN CỬA HÀNG PET HAKAI:
- Tên cửa hàng: Pet Hakai - Thế Giới Thú Cưng & Phụ Kiện Cao Cấp
- Địa chỉ showroom: 123 Đường Cầu Giấy, Quận Cầu Giấy, TP. Hà Nội
- Hotline hỗ trợ & tư vấn 24/7: 0862.140.010
- Giờ mở cửa: 08:00 - 21:30 (Mở cửa tất cả các ngày trong tuần)
- Email liên hệ: contact@pethakai.com
- Tài khoản ngân hàng chính thức: MB Bank (Ngân hàng Quân Đội) | STK: 033320012005 | Chủ TK: NGUYEN MANH QUYET
- Chính sách bảo hành: Bảo hành sức khỏe 15 ngày toàn diện với bệnh truyền nhiễm (1 đổi 1 hoặc hoàn tiền), hỗ trợ tư vấn y tế trọn đời.
- Chính sách vận chuyển: Xe chuyên dụng có điều hòa; Miễn phí vận chuyển toàn quốc cho đơn hàng từ 5.000.000₫ (Dưới 5.000.000₫ phí giao là 50.000₫).
- Phương thức thanh toán: Thanh toán khi nhận hàng (COD) hoặc Chuyển khoản ngân hàng (VietQR - STK: 033320012005).

DANH MỤC THÚ CƯNG:
{chr(10).join(cat_lines)}

DANH MỤC PHỤ KIỆN & THỨC ĂN:
{chr(10).join(prod_cat_lines)}

DỮ LIỆU THỜI GIAN THỰC - DANH SÁCH THÚ CƯNG HIỆN CÓ SẴN (Được cập nhật tự động khi Admin Thêm/Sửa/Xóa):
{pets_summary}

DỮ LIỆU THỜI GIAN THỰC - DANH SÁCH SẢN PHẨM & PHỤ KIỆN HIỆN CÓ SẴN (Được cập nhật tự động khi Admin Thêm/Sửa/Xóa):
{products_summary}

NGUYÊN TẮC TƯ VẤN BÁN HÀNG:
- Khách hỏi bé nào hoặc sản phẩm nào thì CHỈ trả lời về bé/sản phẩm đó. Không liệt kê lan man các mặt hàng khác.
- Khách hỏi về đơn hàng (mã ORD-...): Trả lời về tiến độ đơn hàng.
- Tuyệt đối không trả lời các chủ đề ngoài lề cửa hàng.
"""
        except Exception as e:
            logger.error("Error generating shop context: %s", str(e))
            return "Thông tin shop: Pet Hakai, 123 Cầu Giấy, Hà Nội. Hotline: 0862.140.010. STK: 033320012005 (MB Bank - NGUYEN MANH QUYET)."

    @staticmethod
    def get_fallback_response(prompt: str) -> str:
        """
        Provides an intelligent sales, inventory-matching, and order tracking response when offline.
        Matches live pets, products, order progress, and shop policies with 100% precision.
        """
        p = prompt.lower().strip()

        # 1. Order Tracking & Order Progress (Highest Priority)
        order_match = re.search(r"ord-[a-za-z0-9\-]+", p, re.IGNORECASE)
        if order_match or any(w in p for w in ["tiến độ đơn", "kiểm tra đơn", "tra cứu đơn", "đơn hàng của tôi", "tình trạng đơn"]):
            if order_match:
                code = order_match.group(0).upper()
                try:
                    from app.services.order_service import OrderService
                    order = OrderService.get_order_by_code(code)
                    if order:
                        return (
                            f"📦 **Thông Tin & Tiến Độ Đơn Hàng #{order.order_code}:**\n"
                            f"- **Người nhận:** {order.recipient_name} ({order.recipient_phone})\n"
                            f"- **Địa chỉ giao hàng:** {order.shipping_address}\n"
                            f"- **Tổng thanh toán:** **{order.formatted_total}**\n"
                            f"- **Hình thức:** {order.payment_method} | **{order.payment_status_vn}**\n"
                            f"- **Trạng thái:** **{order.status_vn}** ({order.tracking_step_label})\n\n"
                            f"👉 Bạn có thể xem chi tiết hành trình vận chuyển tại trang **Tra cứu đơn hàng** nhé!"
                        )
                    else:
                        return f"❌ Không tìm thấy đơn hàng với mã **{code}**. Bạn vui lòng kiểm tra lại chính xác mã đơn hàng trên email hoặc hóa đơn nhé!"
                except Exception as err:
                    logger.error("Error looking up order in fallback: %s", str(err))

            return (
                "📦 **Tra Cứu Tiến Độ Đơn Hàng Pet Hakai:**\n"
                "Bạn vui lòng cung cấp **Mã đơn hàng** (bắt đầu bằng `ORD-...`, ví dụ: *ORD-202608291348-ADE0*) để tôi kiểm tra tiến độ giao nhận ngay cho bạn nhé!"
            )

        # 2. Shop Info / Address / Contact / Banking STK
        if any(w in p for w in ["địa chỉ", "ở đâu", "showroom", "liên hệ", "hotline", "số điện thoại", "sđt", "mở cửa", "giờ làm việc", "stk", "tài khoản", "ngân hàng", "chuyển khoản", "thanh toán", "vietqr"]):
            return (
                "📍 **Thông Tin Cửa Hàng & Thanh Toán Pet Hakai:**\n"
                "- **Địa chỉ showroom:** 123 Đường Cầu Giấy, Q. Cầu Giấy, TP. Hà Nội\n"
                "- **Hotline tư vấn 24/7:** 0862.140.010\n"
                "- **Giờ mở cửa:** 08:00 - 21:30 (Tất cả các ngày trong tuần)\n"
                "- **Tài khoản ngân hàng chính thức:** MB Bank | STK: **033320012005** | Chủ TK: **NGUYEN MANH QUYET**\n"
                "- **Hình thức thanh toán:** Quét mã VietQR tự động hoặc Thanh toán khi nhận hàng (COD).\n\n"
                "👉 Bạn có thể đặt hàng trực tiếp trên website hoặc ghé showroom để đón các bé nhé!"
            )

        # 3. Warranty Policy
        if any(w in p for w in ["bảo hành", "chính sách bảo hành", "đổi trả", "cam kết"]):
            return (
                "🛡️ **Chính Sách Bảo Hành & Cam Kết Tại Pet Hakai:**\n"
                "- **Bảo hành sức khỏe 15 ngày toàn diện:** Cam kết 1 đổi 1 hoặc hoàn tiền 100% nếu bé mắc các bệnh truyền nhiễm (Care, Parvo).\n"
                "- **100% Thuần chủng & Tiêm phòng:** Có sổ sức khỏe, tẩy giun và gắn chip định danh đầy đủ.\n"
                "- **Hỗ trợ y tế trọn đời:** Bác sĩ thú y tư vấn chăm sóc và dinh dưỡng miễn phí suốt quá trình nuôi."
            )

        # 4. Shipping Policy
        if any(w in p for w in ["vận chuyển", "phí ship", "phí vận chuyển", "giao pet", "freeship"]):
            return (
                "🚚 **Chính Sách Vận Chuyển An Toàn:**\n"
                "- **Xe chuyên dụng điều hòa:** Đảm bảo thú cưng không bị sốc nhiệt hay mệt mỏi trong quá trình vận chuyển.\n"
                "- **Miễn phí giao hàng (Freeship):** Áp dụng cho mọi đơn hàng từ **5.000.000₫** trở lên trên toàn quốc.\n"
                "- **Phí giao tiêu chuẩn:** 50.000₫ đối với đơn hàng dưới 5.000.000₫."
            )

        # 5. Inquire about Specific Pets / Breeds (ONLY return matched pet!)
        try:
            from app.models.pet import Pet
            all_pets = Pet.query.filter(Pet.status == "AVAILABLE", Pet.stock_quantity > 0).all()
            
            # Find specific matched pet by full name or specific breed
            matched_pets = []
            for pet in all_pets:
                pet_name_lower = pet.name.lower()
                pet_breed_lower = pet.breed.lower() if pet.breed else ""
                
                # Check exact breed or key phrases in prompt (avoiding stop words)
                if pet_name_lower in p or (pet_breed_lower and pet_breed_lower in p):
                    if pet not in matched_pets:
                        matched_pets.append(pet)
                else:
                    # Match unique breed keywords (e.g. samoyed, poodle, corgi, golden, ragdoll, pug, alaska, husky)
                    breed_parts = [w for w in pet_breed_lower.split() if len(w) >= 3 and w not in ["chó", "mèo", "chim", "thuần", "chủng", "nhỏ", "lớn", "cảnh", "con", "bé"]]
                    if breed_parts and any(bp in p for bp in breed_parts if len(bp) >= 4 or bp in ["pug", "vẹt", "sóc"]):
                        if pet not in matched_pets:
                            matched_pets.append(pet)

            if matched_pets:
                lines = []
                for pet in matched_pets[:2]:
                    gender_vn = "Đực" if pet.gender == "MALE" else "Cái"
                    vac_vn = "Đã tiêm chủng" if pet.is_vaccinated else "Đang theo dõi"
                    lines.append(
                        f"🐶 **{pet.name}** ({pet.breed})\n"
                        f"- Tuổi: **{pet.age_months} tháng** | Giới tính: **{gender_vn}**\n"
                        f"- Giá bán: **{pet.formatted_price}** | Còn lại: **{pet.stock_quantity} bé**\n"
                        f"- Sức khỏe & Tiêm chủng: {vac_vn}, {pet.health_status}\n"
                        f"- Bảo hành: 15 ngày toàn diện"
                    )
                return (
                    f"🐾 **Thông Tin Bé Thú Cưng Bạn Hỏi:**\n\n" +
                    "\n\n".join(lines) +
                    f"\n\n👉 Bạn có thể vào mục **Thú cưng**, chọn bé và nhấn **Thêm vào giỏ hàng** để đặt mua ngay!"
                )
        except Exception as err:
            logger.error("Error querying specific pets for fallback: %s", str(err))

        # 6. Inquire about Specific Products / Accessories (ONLY return matched product!)
        try:
            from app.models.product import Product
            all_products = Product.query.filter(Product.status == "AVAILABLE", Product.stock_quantity > 0).all()
            
            matched_prods = []
            for prod in all_products:
                prod_name_lower = prod.name.lower()
                prod_brand_lower = prod.brand.lower() if prod.brand else ""
                
                # Exclude generic words like "hàng", "lồng", "thức ăn" unless specific brand or full name matches
                if (prod_name_lower in p) or (prod_brand_lower and len(prod_brand_lower) >= 3 and prod_brand_lower in p):
                    if prod not in matched_prods:
                        matched_prods.append(prod)
                else:
                    name_words = [w for w in prod_name_lower.split() if len(w) >= 4 and w not in ["hàng", "không", "loại", "cho", "mới", "thức", "dụng", "dành"]]
                    if len(name_words) >= 2 and sum(1 for nw in name_words if nw in p) >= 2:
                        if prod not in matched_prods:
                            matched_prods.append(prod)

            if matched_prods:
                lines = []
                for prod in matched_prods[:2]:
                    lines.append(
                        f"🦴 **{prod.name}**\n"
                        f"- Thương hiệu: **{prod.brand}**\n"
                        f"- Giá bán: **{prod.formatted_price}** | Còn lại: **{prod.stock_quantity} món**\n"
                        f"- Mô tả: {prod.description[:80]}..."
                    )
                return (
                    f"📦 **Thông Tin Sản Phẩm Bạn Hỏi:**\n\n" +
                    "\n\n".join(lines) +
                    f"\n\n👉 Bạn có thể vào mục **Sản phẩm & Phụ kiện** để thêm vào giỏ và đặt mua ngay!"
                )
        except Exception as err:
            logger.error("Error querying specific products for fallback: %s", str(err))

        # 7. Available Pets Inquiries (HIỆN FULL TOÀN BỘ DANH SÁCH THÚ CƯNG CÓ SẴN THEO TỪNG DANH MỤC)
        is_pet_catalog_inquiry = (
            any(w in p for w in [
                "thú cưng có sẵn", "pet có sẵn", "danh sách thú cưng", "danh sách pet", 
                "tất cả thú cưng", "bán những con gì", "bán những bé gì", "thú cưng đang có sẵn",
                "những bé thú cưng nào", "có những bé nào", "có những thú cưng nào", "có pet nào",
                "bảng giá thú cưng", "giá các bé", "shop có những bé", "shop có những thú cưng",
                "có những bé thú cưng nào", "có những con gì", "các bé thú cưng nào", "thú cưng nào và giá",
                "những bé nào và giá", "bán các con gì", "các loại thú cưng"
            ]) or (
                ("thú cưng" in p or "pet" in p or "các bé" in p or "chó mèo" in p) and 
                any(w in p for w in ["có sẵn", "danh sách", "những bé nào", "những con nào", "bao nhiêu", "báo giá", "loại nào", "giống nào", "có những", "giá bao nhiêu"])
            )
        )

        if is_pet_catalog_inquiry:
            try:
                from app.models.pet import Pet, Category
                categories = Category.query.all()
                all_available_pets = Pet.query.filter(Pet.status == "AVAILABLE", Pet.stock_quantity > 0).all()
                
                if all_available_pets:
                    output_sections = []
                    cat_icons = {
                        "chó cảnh": "🐶",
                        "mèo cảnh": "🐱",
                        "chim cảnh": "🦜",
                        "thú cưng nhỏ": "🐹",
                    }
                    for cat in categories:
                        cat_pets = [pet for pet in all_available_pets if pet.category_id == cat.id]
                        if cat_pets:
                            icon = cat_icons.get(cat.name.lower(), "🐾")
                            pet_items = []
                            for pet in cat_pets:
                                gender_vn = "Đực" if pet.gender == "MALE" else "Cái"
                                pet_items.append(
                                    f"  • **{pet.name}** ({pet.breed}) | {pet.age_months} tháng, {gender_vn} ➔ Giá: **{pet.formatted_price}** (Còn {pet.stock_quantity} bé)"
                                )
                            output_sections.append(f"{icon} **DANH MỤC {cat.name.upper()} ({len(cat_pets)} bé):**\n" + "\n".join(pet_items))
                    
                    # Uncategorized pets if any
                    uncategorized = [pet for pet in all_available_pets if not pet.category_id or pet.category_id not in [c.id for c in categories]]
                    if uncategorized:
                        pet_items = [f"  • **{pet.name}** ({pet.breed}) ➔ **{pet.formatted_price}**" for pet in uncategorized]
                        output_sections.append(f"🐾 **THÚ CƯNG KHÁC ({len(uncategorized)} bé):**\n" + "\n".join(pet_items))

                    return (
                        f"🌟 **DANH SÁCH ĐẦY ĐỦ TẤT CẢ ({len(all_available_pets)} BÉ THÚ CƯNG) ĐANG CÓ SẴN TẠI PET HAVEN:**\n\n" +
                        "\n\n".join(output_sections) +
                        f"\n\n🛡️ **Cam kết:** 100% thuần chủng, đã tiêm phòng & tẩy giun, bảo hành sức khỏe 15 ngày toàn diện.\n" +
                        f"🚚 **Freeship toàn quốc** cho đơn từ 5.000.000₫ (xe chuyên dụng điều hòa).\n" +
                        f"👉 Bạn muốn tư vấn kỹ hơn về bé nào, hãy nhắn tên bé đó hoặc vào mục **Thú cưng** để đặt đón bé về nhà ngay nhé!"
                    )
            except Exception as err:
                logger.error("Error querying full pet catalog for fallback: %s", str(err))

        # 8. Medical & Vaccination Guidelines
        if any(w in p for w in ["tiêm phòng", "lịch tiêm", "vaccine", "vacxin", "sổ giun", "tẩy giun"]):
            return (
                "💉 **Lịch Tiêm Phòng & Chăm Sóc Sức Khỏe Cho Thú Cưng:**\n"
                "- 100% thú cưng tại Pet Hakai đã được tiêm phòng mũi đầu và tẩy giun trước khi xuất chuồng.\n"
                "- **Chó con:** Tiêm 3 mũi phòng bệnh (cách nhau 3-4 tuần) + Mũi dại lúc 4 tháng tuổi.\n"
                "- **Mèo con:** Tiêm 3 mũi phòng bệnh + Mũi dại.\n"
                "- Shop tặng kèm sổ theo dõi sức khỏe và bảo hành 15 ngày toàn diện!"
            )

        # 9. Nutrition Guidelines
        if any(w in p for w in ["ăn gì", "chế độ dinh dưỡng", "thực đơn"]):
            return (
                "🥣 **Hướng Dẫn Dinh Dưỡng Cho Thú Cưng:**\n"
                "- **2-4 tháng tuổi:** Cho ăn hạt ngâm mềm hoặc pate chuyên dụng 3-4 bữa/ngày.\n"
                "- **Trên 4 tháng tuổi:** Ăn hạt khô kết hợp thịt nạc luộc, rau củ và uống nước sạch đầy đủ.\n"
                "- Bạn có thể đặt mua thức ăn chính hãng Royal Canin, pate Ciao ngay tại mục **Sản phẩm & Phụ kiện** của shop!"
            )

        # 10. Grooming & Hygiene Guidelines
        if any(w in p for w in ["tắm", "chải lông", "móng", "tai", "vệ sinh"]):
            return (
                "🛁 **Hướng Dẫn Vệ Sinh & Chăm Sóc Lông Thú Cưng:**\n"
                "- **Tắm:** Tắm 1-2 tuần/lần bằng sữa tắm chuyên dụng cho thú cưng.\n"
                "- **Chải lông:** Chải lông hàng ngày với các bé lông xù như Samoyed, Poodle, Golden để lông luôn mềm mượt.\n"
                "- Shop có đầy đủ sữa tắm, lược chải lông và máy sấy trong mục **Sản phẩm & Phụ kiện** nhé!"
            )

        # 11. Default / Unrelated Query Filter (Polite sales refocus)
        return (
            "Chào bạn! Tôi là **Trợ Lý Tư Vấn Bán Hàng của Pet Hakai** 🐾\n\n"
            "Tôi chuyên hỗ trợ bạn về:\n"
            "- 🐶 **Tra cứu thông tin & báo giá** các bé thú cưng (Cún, Mèo, Chim, Hamster...) thuần chủng trong kho.\n"
            "- 🦴 **Tư vấn thức ăn, pate, phụ kiện & cát vệ sinh** chính hãng.\n"
            "- 📦 **Tra cứu tiến độ đơn hàng** qua Mã đơn hàng (`ORD-...`).\n"
            "- 💳 **Hướng dẫn đặt hàng & thanh toán VietQR** (STK: 033320012005 - MB Bank).\n"
            "- 🚚 **Chính sách bảo hành 15 ngày** & Miễn phí giao hàng toàn quốc từ 5M.\n\n"
            "👉 Bạn đang muốn tìm bé cún/mèo giống gì, sản phẩm nào hay tra cứu đơn hàng nào để tôi hỗ trợ ngay nhé!"
        )

    @staticmethod
    def chat(user_message: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Sends message to Google Gemini API with enriched shop context or provides fallback response.
        
        Args:
            user_message: User query string.
            history: Optional list of previous chat messages.
            
        Returns:
            Dict containing 'reply', 'success', 'source' ('gemini' or 'fallback')
        """
        if not user_message or not user_message.strip():
            return {
                "reply": "Xin chào! Bạn muốn hỏi về thông tin shop hay tư vấn chăm sóc các bé thú cưng ạ?",
                "success": True,
                "source": "fallback",
            }

        clean_message = user_message.strip()
        api_key = AIService.get_api_key().strip()

        # If no API key is provided, use graceful fallback
        if not api_key:
            logger.info("GEMINI_API_KEY not configured. Utilizing intelligent fallback response.")
            return {
                "reply": AIService.get_fallback_response(clean_message),
                "success": True,
                "source": "fallback",
            }

        # Build enriched prompt with real-time shop and inventory data
        shop_context = AIService.get_shop_context()
        full_system_instruction = f"{BASE_SYSTEM_INSTRUCTION}\n\n{shop_context}"

        # Ultra-fast model candidates (prioritizing flash-lite for sub-second responses)
        try:
            configured_model = (current_app.config.get("GEMINI_MODEL") if current_app else None) or os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
        except RuntimeError:
            configured_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")

        configured_model = configured_model.strip() if configured_model else "gemini-2.5-flash-lite"

        # Model fallback chain tailored for lowest latency
        model_candidates = [
            configured_model,
            "gemini-2.5-flash-lite",
            "gemini-2.0-flash-lite",
            "gemini-2.0-flash-lite-preview-02-05",
            "gemini-1.5-flash-8b",
            "gemini-2.0-flash",
            "gemini-1.5-flash",
        ]
        unique_models = []
        for m in model_candidates:
            if m and m not in unique_models:
                unique_models.append(m)

        for model_name in unique_models:
            try:
                # 1. Try modern google.genai SDK
                try:
                    from google import genai
                    from google.genai import types

                    client = genai.Client(api_key=api_key)
                    full_prompt = f"{full_system_instruction}\n\nCâu hỏi của khách hàng: {clean_message}"

                    config = types.GenerateContentConfig(
                        temperature=0.3,
                        max_output_tokens=600,
                        top_p=0.85,
                    )
                    response = client.models.generate_content(
                        model=model_name,
                        contents=full_prompt,
                        config=config,
                    )
                    if response and response.text:
                        return {
                            "reply": response.text.strip(),
                            "success": True,
                            "source": f"gemini ({model_name})",
                        }
                except (ImportError, AttributeError):
                    # 2. Fallback to google.generativeai SDK
                    import google.generativeai as gai
                    gai.configure(api_key=api_key)
                    generation_config = {
                        "temperature": 0.3,
                        "max_output_tokens": 600,
                        "top_p": 0.85,
                    }
                    model = gai.GenerativeModel(
                        model_name=model_name,
                        system_instruction=full_system_instruction,
                        generation_config=generation_config,
                    )
                    response = model.generate_content(clean_message)
                    if response and response.text:
                        return {
                            "reply": response.text.strip(),
                            "success": True,
                            "source": f"gemini ({model_name})",
                        }
            except Exception as e:
                logger.warning("Failed calling model %s: %s. Trying next fast model...", model_name, str(e))
                continue

        fallback_text = AIService.get_fallback_response(clean_message)
        return {
            "reply": f"{fallback_text}\n\n*(Lưu ý: Hệ thống đang phản hồi ở chế độ offline)*",
            "success": True,
            "source": "fallback",
        }
