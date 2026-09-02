"""
AI Routes Blueprint.
Provides API endpoint for the Google Gemini Pet Care Consultation Chatbot.
"""

import logging
from flask import Blueprint, request, jsonify
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)
ai_bp = Blueprint("ai", __name__, url_prefix="/api")


@ai_bp.route("/chat", methods=["POST"])
def chat():
    """
    Asynchronous JSON endpoint for Pet Care Consultation AI Chatbot.
    
    Payload:
        {
            "message": "Cún 3 tháng tuổi nên cho ăn gì?",
            "history": [...]
        }
        
    Response:
        {
            "success": true,
            "reply": "...",
            "source": "gemini" | "fallback"
        }
    """
    if not request.is_json:
        return jsonify({
            "success": False,
            "reply": "Yêu cầu phải có định dạng JSON.",
            "source": "error"
        }), 400

    data = request.get_json() or {}
    user_message = data.get("message", "").strip()
    history = data.get("history", [])

    if not user_message:
        return jsonify({
            "success": False,
            "reply": "Vui lòng nhập nội dung câu hỏi.",
            "source": "error"
        }), 400

    try:
        response_data = AIService.chat(user_message, history)
        return jsonify(response_data), 200
    except Exception as e:
        logger.error("Error in /api/chat endpoint: %s", str(e))
        return jsonify({
            "success": True,
            "reply": AIService.get_fallback_response(user_message),
            "source": "fallback"
        }), 200
