"""
Unit and Integration Tests for AI Chatbot Service.
Tests Gemini API interaction, live shop context generation, fallbacks, and the /api/chat HTTP endpoint.
"""

import pytest
from unittest.mock import patch
from app.services.ai_service import AIService


def test_ai_fallback_responses(app):
    """Test domain-specific offline fallback responses."""
    with app.app_context():
        # 1. Vaccination query fallback
        res_vaccine = AIService.get_fallback_response("Khi nào nên tiêm phòng cho cún con?")
        assert "tiêm phòng" in res_vaccine.lower() or "mũi" in res_vaccine.lower()

        # 2. Nutrition query fallback
        res_nutrition = AIService.get_fallback_response("Mèo con 2 tháng tuổi nên ăn gì?")
        assert "dinh dưỡng" in res_nutrition.lower() or "bữa" in res_nutrition.lower()

        # 3. Grooming query fallback
        res_grooming = AIService.get_fallback_response("Bao lâu thì tắm và chải lông cho cún?")
        assert "tắm" in res_grooming.lower() or "chải lông" in res_grooming.lower()

        # 4. Shop info & Address query fallback
        res_address = AIService.get_fallback_response("Shop ở đâu, cho tôi địa chỉ và hotline?")
        assert "123" in res_address and "cầu giấy" in res_address.lower()
        assert "0862.140.010" in res_address

        # 5. Warranty query fallback
        res_warranty = AIService.get_fallback_response("Chính sách bảo hành như thế nào?")
        assert "15 ngày" in res_warranty.lower()

        # 6. Shipping query fallback
        res_shipping = AIService.get_fallback_response("Phí vận chuyển và freeship ra sao?")
        assert "5.000.000" in res_shipping or "miễn phí" in res_shipping.lower()

        # 7. General fallback
        res_general = AIService.get_fallback_response("Xin chào")
        assert "pet hakai" in res_general.lower()


def test_ai_shop_context_generation(app, init_db):
    """Test dynamic generation of shop info and available pets context for Gemini prompt."""
    with app.app_context():
        context = AIService.get_shop_context()
        assert "Pet Hakai" in context
        assert "123 Đường Cầu Giấy" in context
        assert "0862.140.010" in context
        assert "Poodle" in context
        assert "Ragdoll" in context


def test_ai_chat_without_api_key(app, init_db):
    """Test AI chat gracefully falls back and includes shop details when no API key is set."""
    with app.app_context():
        with patch.object(AIService, "get_api_key", return_value=""):
            result = AIService.chat("Địa chỉ shop ở đâu vậy?")
            assert result["success"] is True
            assert result["source"] == "fallback"
            assert "Cầu Giấy" in result["reply"]


def test_ai_chat_endpoint_success(client, init_db):
    """Test /api/chat endpoint with valid JSON payload."""
    resp = client.post(
        "/api/chat",
        json={"message": "Shop có những bé cún mèo nào?"},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["success"] is True
    assert "reply" in data
    assert len(data["reply"]) > 0


def test_ai_chat_endpoint_validation(client):
    """Test /api/chat validation for empty input and non-JSON requests."""
    # Empty message
    resp_empty = client.post(
        "/api/chat",
        json={"message": ""},
        headers={"Content-Type": "application/json"},
    )
    assert resp_empty.status_code == 400

    # Non JSON request
    resp_non_json = client.post("/api/chat", data="not a json")
    assert resp_non_json.status_code == 400


def test_ai_auto_update_on_pet_and_product_crud(app, init_db):
    """
    Test that AIService dynamically and automatically reflects changes in real-time
    when Pets or Products are Added, Updated, or Deleted.
    """
    from app.services.pet_service import PetService
    from app.services.product_service import ProductService

    with app.app_context():
        # 1. Initial check: verify seeded items exist
        ctx1 = AIService.get_shop_context()
        assert "DANH SÁCH THÚ CƯNG HIỆN CÓ SẴN" in ctx1
        assert "DANH SÁCH SẢN PHẨM & PHỤ KIỆN HIỆN CÓ SẴN" in ctx1

        # 2. Add a new unique Pet and unique Product
        new_pet, _ = PetService.create_pet(
            name="Cún Border Collie Siêu Thông Minh",
            category_id=1,
            breed="Border Collie",
            price=18000000,
            stock_quantity=3,
        )
        new_prod, _ = ProductService.create_product(
            name="Vòng Cổ Định Vị GPS Thông Minh Cho Thú Cưng",
            category_id=2,
            price=850000,
            stock_quantity=15,
            brand="PetTech",
        )

        # Context MUST automatically include the new pet and product
        ctx2 = AIService.get_shop_context()
        assert "Border Collie Siêu Thông Minh" in ctx2
        assert "Vòng Cổ Định Vị GPS Thông Minh" in ctx2

        # 3. Update Pet Price & Product Stock
        PetService.update_pet(
            pet_id=new_pet.id,
            name="Cún Border Collie Champion",
            category_id=1,
            breed="Border Collie",
            price=25000000,
            stock_quantity=2,
        )
        ProductService.update_product(
            product_id=new_prod.id,
            name="Vòng Cổ Định Vị GPS Thông Minh Pro Max",
            category_id=2,
            price=990000,
            stock_quantity=8,
            brand="PetTech Global",
        )

        # Context MUST automatically reflect the updated name and price
        ctx3 = AIService.get_shop_context()
        assert "Border Collie Champion" in ctx3
        assert "25.000.000" in ctx3
        assert "Vòng Cổ Định Vị GPS Thông Minh Pro Max" in ctx3
        assert "990.000" in ctx3

        # 4. Delete Pet and Product
        PetService.delete_pet(new_pet.id)
        ProductService.delete_product(new_prod.id)

        # Context MUST automatically omit the deleted items
        ctx4 = AIService.get_shop_context()
        assert "Border Collie Champion" not in ctx4
        assert "Vòng Cổ Định Vị GPS Thông Minh Pro Max" not in ctx4


def test_ai_sales_focus_and_breed_matching(app, init_db):
    """
    Test that AIService specifically identifies pet breeds/names for sales
    and politely deflects off-topic queries.
    """
    with app.app_context():
        # 1. Test exact pet/breed query (e.g. Poodle, Ragdoll)
        res_poodle = AIService.get_fallback_response("Cún Poodle Tiny, giống Poodle 2 tháng tuổi")
        assert "Poodle" in res_poodle
        assert "Giá bán" in res_poodle or "₫" in res_poodle
        assert "giỏ hàng" in res_poodle.lower() or "đặt hàng" in res_poodle.lower()

        # 2. Test exact product query (e.g. Royal Canin)
        res_prod = AIService.get_fallback_response("Tôi muốn mua hạt Royal Canin cho chó con")
        assert "Royal Canin" in res_prod
        assert "Giá bán" in res_prod or "₫" in res_prod

        # 3. Test unrelated query deflection (Sales focus)
        res_offtopic = AIService.get_fallback_response("Giải giúp tôi phương trình bậc 2 x^2 + 5x + 6 = 0")
        assert "Trợ Lý" in res_offtopic or "Pet Hakai" in res_offtopic
        assert "thú cưng" in res_offtopic.lower()


def test_ai_order_tracking_query(app, init_db):
    """
    Test that AIService specifically identifies order code inquiries (e.g. ORD-...)
    and returns exact order progress rather than products or other pets.
    """
    from app.services.order_service import OrderService
    from app.services.cart_service import CartService

    with app.app_context():
        fake_session = {}
        CartService.add_to_cart(fake_session, pet_id=1, quantity=1)
        order, err = OrderService.checkout(
            session=fake_session,
            user_id=1,
            recipient_name="Phạm Tiến Độ Test",
            recipient_phone="0988776655",
            shipping_address="100 Cầu Giấy, Hà Nội",
            payment_method="BANKING",
        )
        assert order is not None

        # 1. Ask about exact order code
        query = f"Tôi muốn hỏi về tiến độ đơn hàng {order.order_code}"
        res = AIService.get_fallback_response(query)
        assert order.order_code in res
        assert "Phạm Tiến Độ Test" in res
        assert "Tiến Độ Đơn Hàng" in res or "Trạng thái" in res
        # Ensure it didn't mistakenly return 'Lồng Vận Chuyển' or other products
        assert "Lồng Vận Chuyển" not in res

        # 2. Ask generally about order tracking without code
        res_gen = AIService.get_fallback_response("Tôi muốn kiểm tra tiến độ đơn hàng")
        assert "Mã đơn hàng" in res_gen or "ORD-" in res_gen


def test_ai_available_pets_list_only_when_requested(app, init_db):
    """
    Test that AIService ONLY declares the FULL available pets list when explicitly asked,
    and returns single pet details without the full list when asked about a specific breed.
    """
    with app.app_context():
        # 1. Asking explicitly for available pets list with full price inquiry
        res_list = AIService.get_fallback_response("Shop hiện đang có những bé thú cưng nào và giá bao nhiêu?")
        assert "DANH SÁCH ĐẦY ĐỦ" in res_list
        assert "CHÓ CẢNH" in res_list or "MÈO CẢNH" in res_list
        assert "Giá:" in res_list or "₫" in res_list

        # 2. Asking with "thú cưng có sẵn"
        res_list2 = AIService.get_fallback_response("thú cưng có sẵn")
        assert "DANH SÁCH ĐẦY ĐỦ" in res_list2

        # 3. Asking about a specific pet breed ONLY (must NOT contain the full list header)
        res_single = AIService.get_fallback_response("Tư vấn cho tôi về bé cún Poodle")
        assert "Poodle" in res_single
        assert "DANH SÁCH ĐẦY ĐỦ" not in res_single




