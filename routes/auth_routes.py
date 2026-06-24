from flask import Blueprint

from controllers.auth_controller import (
    register,
    login
)

auth_bp = Blueprint(
    "auth",
    __name__
)

# Register User
auth_bp.route(
    "/register",
    methods=["POST"]
)(register)

# Login User
auth_bp.route(
    "/login",
    methods=["POST"]
)(login)