"""Starter HMAC-SHA256 webhook signature verifier (CORE-301)."""
import hashlib
import hmac


def sign_payload(secret: str, raw_body: bytes) -> str:
    return hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()


def verify_signature(secret: str, raw_body: bytes, received_sig: str) -> bool:
    expected = sign_payload(secret, raw_body)
    return hmac.compare_digest(expected, received_sig)


if __name__ == "__main__":
    secret = "demo_campus_webhook_key"
    body = b'{"ticket_id": 101, "urgent": true}'
    sig = sign_payload(secret, body)
    print("Valid signature check:", verify_signature(secret, body, sig))
    print("Tampered payload check:", verify_signature(secret, b'{"ticket_id": 999}', sig))
