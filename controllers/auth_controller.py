import os
import re
import base64

from flask import request, jsonify

from database.db_config import cursor, db
from services.face_service import verify_face


# ==========================
# REGISTER USER
# ==========================

def register():

    try:

        data = request.json

        name = data["name"]
        customer_id = data["customerId"]
        mobile = data["mobile"]
        email = data["email"]
        account = data["account"]
        password = data["password"]
        face_image = data["faceImage"]

        # Strong Password Validation
        password_pattern = re.compile(
            r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$'
        )

        if not password_pattern.match(password):

            return jsonify({
                "success": False,
                "message": "Password must contain at least 8 characters, one uppercase letter, one lowercase letter, one number and one special character."
            })

        # Check Existing Account
        cursor.execute(
            "SELECT * FROM users WHERE account=%s",
            (account,)
        )

        user = cursor.fetchone()

        if user:

            return jsonify({
                "success": False,
                "message": "Account Already Exists"
            })

        if not face_image:

            return jsonify({
                "success": False,
                "message": "Please Capture Face Image"
            })

        os.makedirs(
            "uploads/faces",
            exist_ok=True
        )

        image_data = face_image.split(",")[1]

        image_path = f"uploads/faces/{customer_id}.jpg"

        with open(image_path, "wb") as f:
            f.write(base64.b64decode(image_data))

        cursor.execute(
            """
            INSERT INTO users
            (
                name,
                customer_id,
                mobile,
                email,
                account,
                password,
                face_path,
                balance
            )
            VALUES(%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                name,
                customer_id,
                mobile,
                email,
                account,
                password,
                image_path,
                245000
            )
        )

        db.commit()

        return jsonify({
            "success": True,
            "message": "Registration Successful",
            "customerId": customer_id
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        })


# ==========================
# LOGIN USER
# ==========================

def login():

    try:

        data = request.json

        account = data["account"]
        password = data["password"]
        face_image = data["faceImage"]

        cursor.execute(
            "SELECT * FROM users WHERE account=%s",
            (account,)
        )

        user = cursor.fetchone()

        if not user:

            return jsonify({
                "success": False,
                "message": "Account Not Found"
            })

        if user["password"] != password:

            return jsonify({
                "success": False,
                "message": "Incorrect Password"
            })

        if not face_image:

            return jsonify({
                "success": False,
                "message": "Please Capture Face"
            })

        os.makedirs(
            "uploads",
            exist_ok=True
        )

        login_path = "uploads/login.jpg"

        image_data = face_image.split(",")[1]

        with open(login_path, "wb") as f:
            f.write(base64.b64decode(image_data))

        face_match = verify_face(
            user["face_path"],
            login_path
        )

        if not face_match:

            return jsonify({
                "success": False,
                "message": "Face Verification Failed"
            })

        return jsonify({
            "success": True,
            "message": "Login Successful",
            "customerId": user["customer_id"],
            "name": user["name"],
            "email": user["email"],
            "mobile": user["mobile"],
            "account": user["account"],
            "balance": float(user["balance"])
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        })