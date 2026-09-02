/**
 * Main Application Utilities
 */

document.addEventListener("DOMContentLoaded", () => {
    // Auto dismiss alerts after 6 seconds
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach((alert) => {
        setTimeout(() => {
            if (alert && alert.parentElement) {
                alert.style.transition = "opacity 0.5s ease";
                alert.style.opacity = "0";
                setTimeout(() => alert.remove(), 500);
            }
        }, 6000);
    });

    // Mobile Menu Drawer Toggle
    const mobileMenuBtn = document.getElementById("mobileMenuBtn");
    const headerNav = document.getElementById("headerNav");
    if (mobileMenuBtn && headerNav) {
        mobileMenuBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            headerNav.classList.toggle("mobile-open");
            const icon = mobileMenuBtn.querySelector("i");
            if (icon) {
                if (headerNav.classList.contains("mobile-open")) {
                    icon.className = "fa-solid fa-xmark";
                } else {
                    icon.className = "fa-solid fa-bars";
                }
            }
        });

        // Close when clicking outside
        document.addEventListener("click", (e) => {
            if (headerNav.classList.contains("mobile-open") && !headerNav.contains(e.target) && !mobileMenuBtn.contains(e.target)) {
                headerNav.classList.remove("mobile-open");
                const icon = mobileMenuBtn.querySelector("i");
                if (icon) icon.className = "fa-solid fa-bars";
            }
        });
    }

    // Dropdown Click-to-Open Controller
    document.addEventListener("click", (e) => {
        const toggleBtn = e.target.closest(".dropdown > a, .dropdown > button, .dropdown-toggle");
        
        // If clicked on a dropdown toggle trigger
        if (toggleBtn) {
            e.preventDefault();
            e.stopPropagation();
            const parentDropdown = toggleBtn.closest(".dropdown");
            
            // Close all other dropdowns
            document.querySelectorAll(".dropdown.open").forEach((dd) => {
                if (dd !== parentDropdown) {
                    dd.classList.remove("open");
                    const btn = dd.querySelector(".dropdown-toggle, button, a");
                    if (btn) btn.setAttribute("aria-expanded", "false");
                }
            });
            
            // Toggle current dropdown
            if (parentDropdown) {
                const isOpening = !parentDropdown.classList.contains("open");
                parentDropdown.classList.toggle("open");
                toggleBtn.setAttribute("aria-expanded", isOpening ? "true" : "false");
            }
            return;
        }

        // If clicked inside dropdown menu item (e.g. on a link), close menu and follow link
        if (e.target.closest(".dropdown-menu a")) {
            document.querySelectorAll(".dropdown.open").forEach((dd) => {
                dd.classList.remove("open");
                const btn = dd.querySelector(".dropdown-toggle, button, a");
                if (btn) btn.setAttribute("aria-expanded", "false");
            });
            return;
        }

        // If clicked outside all dropdowns, close everything
        if (!e.target.closest(".dropdown")) {
            document.querySelectorAll(".dropdown.open").forEach((dd) => {
                dd.classList.remove("open");
                const btn = dd.querySelector(".dropdown-toggle, button, a");
                if (btn) btn.setAttribute("aria-expanded", "false");
            });
        }
    });

    // Close open dropdowns on Escape key
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            document.querySelectorAll(".dropdown.open").forEach((dd) => {
                dd.classList.remove("open");
                const btn = dd.querySelector(".dropdown-toggle, button, a");
                if (btn) btn.setAttribute("aria-expanded", "false");
            });
        }
    });

    // Ensure all background and hero videos autoplay smoothly
    document.querySelectorAll("video").forEach((vid) => {
        vid.muted = true;
        vid.defaultMuted = true;
        const playPromise = vid.play();
        if (playPromise !== undefined) {
            playPromise.catch(() => {
                // User interaction fallback
                const triggerPlay = () => {
                    vid.play();
                    document.removeEventListener("click", triggerPlay);
                    document.removeEventListener("scroll", triggerPlay);
                };
                document.addEventListener("click", triggerPlay, { once: true });
                document.addEventListener("scroll", triggerPlay, { once: true });
            });
        }
    });
});

/**
 * Toast Notification Utility
 */
window.showToast = function(message, type = "info") {
    let container = document.querySelector(".toast-container");
    if (!container) {
        container = document.createElement("div");
        container.className = "toast-container";
        document.body.appendChild(container);
    }

    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    
    let icon = "fa-circle-info";
    if (type === "success") icon = "fa-circle-check text-success";
    if (type === "danger") icon = "fa-circle-exclamation text-danger";
    if (type === "warning") icon = "fa-triangle-exclamation text-warning";

    toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transition = "all 0.4s ease";
        setTimeout(() => toast.remove(), 400);
    }, 3500);
};

/**
 * Currency Formatter Helper (VND)
 */
window.formatVND = function(amount) {
    return new Intl.NumberFormat("vi-VN", {
        style: "currency",
        currency: "VND",
    }).format(amount).replace("₫", "₫");
};

/**
 * Customer Review Modal & Submission Handlers
 */
window.openReviewModal = function() {
    const modal = document.getElementById("reviewModal");
    if (modal) {
        modal.classList.add("show");
        modal.style.display = "block";
        document.body.classList.add("modal-open");
        
        let backdrop = document.querySelector(".modal-backdrop");
        if (!backdrop) {
            backdrop = document.createElement("div");
            backdrop.className = "modal-backdrop fade show";
            document.body.appendChild(backdrop);
            backdrop.addEventListener("click", window.closeReviewModal);
        }
    }
};

window.closeReviewModal = function() {
    const modal = document.getElementById("reviewModal");
    if (modal) {
        modal.classList.remove("show");
        modal.style.display = "none";
        document.body.classList.remove("modal-open");
        
        const backdrop = document.querySelector(".modal-backdrop");
        if (backdrop) backdrop.remove();
    }
};

// Initialize star rating picker
document.addEventListener("DOMContentLoaded", () => {
    const starSelector = document.getElementById("starRatingSelector");
    if (starSelector) {
        const stars = starSelector.querySelectorAll(".star-opt");
        const ratingInput = document.getElementById("selectedRatingInput");
        
        stars.forEach((star) => {
            star.addEventListener("click", () => {
                const rating = parseInt(star.getAttribute("data-rating"));
                ratingInput.value = rating;
                
                stars.forEach((s) => {
                    const r = parseInt(s.getAttribute("data-rating"));
                    if (r <= rating) {
                        s.classList.add("active");
                        s.classList.remove("fa-regular");
                        s.classList.add("fa-solid");
                    } else {
                        s.classList.remove("active");
                        s.classList.remove("fa-solid");
                        s.classList.add("fa-regular");
                    }
                });
            });
        });
    }
});

window.handleReviewSubmit = async function(e) {
    e.preventDefault();
    const form = e.target;
    const btn = document.getElementById("btnSubmitReview");
    const formData = new FormData(form);
    const payload = {
        user_name: formData.get("user_name"),
        pet_name: formData.get("pet_name"),
        comment: formData.get("comment"),
        rating: parseInt(formData.get("rating") || 5),
    };

    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Đang gửi...';
    }

    try {
        const res = await fetch("/api/reviews", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });
        const data = await res.json();

        if (data.success) {
            window.showToast(data.message, "success");
            window.closeReviewModal();
            form.reset();

            // Prepend new review card to reviews container
            const container = document.getElementById("reviews-container");
            if (container && data.review) {
                const r = data.review;
                let starHtml = "";
                for (let i = 0; i < r.rating; i++) starHtml += '<i class="fa-solid fa-star text-warning"></i> ';
                for (let i = 0; i < (5 - r.rating); i++) starHtml += '<i class="fa-regular fa-star text-muted"></i> ';

                const newCard = document.createElement("div");
                newCard.className = "review-card";
                newCard.style.animation = "fadeIn 0.5s ease";
                newCard.innerHTML = `
                    <div class="review-header">
                        <img src="${r.user_avatar}" alt="${r.user_name}" class="review-avatar">
                        <div class="review-user-info">
                            <div class="review-user-name">
                                ${r.user_name}
                                <span class="verified-buyer-badge"><i class="fa-solid fa-circle-check"></i> Đã mua pet</span>
                            </div>
                            <div class="review-pet-tag">
                                <i class="fa-solid fa-paw"></i> ${r.pet_name}
                            </div>
                        </div>
                        <div class="review-date">${r.created_at}</div>
                    </div>
                    <div class="review-rating">${starHtml}</div>
                    <p class="review-comment">"${r.comment}"</p>
                `;
                container.prepend(newCard);
            }
        } else {
            window.showToast(data.message || "Không thể gửi đánh giá", "danger");
        }
    } catch (err) {
        console.error("Review submit error:", err);
        window.showToast("Lỗi kết nối máy chủ. Vui lòng thử lại sau.", "danger");
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '<i class="fa-solid fa-paper-plane"></i> Gửi đánh giá ngay';
        }
    }
};

/**
 * Zalo QR Modal Handlers
 */
window.openZaloModal = function() {
    const modal = document.getElementById("zaloQrModal");
    if (modal) {
        modal.classList.add("show");
        modal.style.display = "block";
        document.body.classList.add("modal-open");

        let backdrop = document.querySelector(".modal-backdrop");
        if (!backdrop) {
            backdrop = document.createElement("div");
            backdrop.className = "modal-backdrop fade show";
            document.body.appendChild(backdrop);
            backdrop.addEventListener("click", window.closeZaloModal);
        }
    }
};

window.closeZaloModal = function() {
    const modal = document.getElementById("zaloQrModal");
    if (modal) {
        modal.classList.remove("show");
        modal.style.display = "none";
        document.body.classList.remove("modal-open");

        const backdrop = document.querySelector(".modal-backdrop");
        if (backdrop) backdrop.remove();
    }
};
