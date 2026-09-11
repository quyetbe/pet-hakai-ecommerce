"""
Main Application Entry Point.
Runs the Flask development server and verifies database connection.
"""

import os
from app import create_app
from app.database import check_database_connection

env_name = os.getenv("FLASK_ENV", "development")
app = create_app(env_name)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    debug = os.getenv("FLASK_DEBUG", "1") == "1"
    
    print("\n=======================================================")
    print(" 🐾 PET HAKAI - WEBSITE E-COMMERCE BÁN THÚ CƯNG 🐾 ")
    print("=======================================================")
    print(f" * Server running on: http://127.0.0.1:{port}")
    print(" * AI Chatbot endpoint: http://127.0.0.1:{port}/api/chat")
    print(" * Database: MySQL (XAMPP localhost:3306)")
    print("=======================================================\n")
    
    # Check database status on startup
    check_database_connection(app)
    
    app.run(host="0.0.0.0", port=port, debug=debug)
