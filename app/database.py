"""
Database Module.
Initializes SQLAlchemy ORM instance and provides safe connection testing.
"""

import logging
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, SQLAlchemyError

logger = logging.getLogger(__name__)

# SQLAlchemy Instance
db = SQLAlchemy()


def check_database_connection(app) -> bool:
    """
    Safely tests database connection with try-catch exception handling.
    
    Args:
        app: Flask application instance.
        
    Returns:
        bool: True if connection is successful, False otherwise.
    """
    with app.app_context():
        try:
            with db.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            logger.info("Database connection successfully established.")
            return True
        except OperationalError as op_err:
            logger.error(
                "Database OperationalError: Could not connect to MySQL server. "
                "Please verify XAMPP MySQL is running on port %s. Error: %s",
                app.config.get("DB_PORT", "3306"),
                str(op_err),
            )
            return False
        except SQLAlchemyError as sa_err:
            logger.error("SQLAlchemy Error during connection check: %s", str(sa_err))
            return False
        except Exception as e:
            logger.error("Unexpected error connecting to database: %s", str(e))
            return False
