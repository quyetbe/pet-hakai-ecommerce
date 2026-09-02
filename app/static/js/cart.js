/**
 * Shopping Cart Interactive Handlers
 */

document.addEventListener("DOMContentLoaded", () => {
    // Global Event Delegation for all Add to Cart buttons
    document.addEventListener("click", async (e) => {
        const btn = e.target.closest(".add-to-cart-btn");
        if (!btn) return;

        e.preventDefault();
        const petId = btn.getAttribute("data-pet-id");
        const productId = btn.getAttribute("data-product-id");
        
        if (!petId && !productId) return;

        const originalHtml = btn.innerHTML;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';
        btn.disabled = true;

        const payload = petId 
            ? { pet_id: parseInt(petId), quantity: 1, item_type: "pet" }
            : { product_id: parseInt(productId), quantity: 1, item_type: "product" };

        try {
            const response = await fetch("/cart/add", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                body: JSON.stringify(payload),
            });

            const data = await response.json();

            if (response.ok && data.success) {
                window.showToast(data.message, "success");
                // Update header badge
                const badge = document.getElementById("cartBadgeCount");
                if (badge && data.cart) {
                    badge.textContent = data.cart.total_items;
                }
            } else {
                window.showToast(data.message || "Không thể thêm vào giỏ hàng.", "danger");
            }
        } catch (err) {
            console.error("Cart error:", err);
            window.showToast("Lỗi kết nối máy chủ.", "danger");
        } finally {
            btn.innerHTML = originalHtml;
            btn.disabled = false;
        }
    });
});

