from functools import wraps

from flask import request, jsonify, g

from backend.utils.security import decode_access_token


def token_required(function):
    @wraps(function)
    def decorated(*args, **kwargs):

        # Step 1: Get Authorization header
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({
                "success": False,
                "message": "Authorization token is required."
            }), 401

        # Step 2: Validate Bearer format
        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "success": False,
                "message": "Invalid authorization header."
            }), 401

        # Step 3: Decode and verify JWT
        token = parts[1]
        payload = decode_access_token(token)

        if payload is None:
            return jsonify({
                "success": False,
                "message": "Invalid or expired token."
            }), 401

        # Step 4: Validate user ID
        try:
            user_id = int(payload["sub"])

            if user_id <= 0:
                raise ValueError

        except (TypeError, ValueError, KeyError):
            return jsonify({
                "success": False,
                "message": "Invalid user identity in token."
            }), 401

        # Step 5: Store authenticated user ID
        g.current_user_id = user_id

        # Step 6: Continue to protected endpoint
        return function(*args, **kwargs)

    return decorated
