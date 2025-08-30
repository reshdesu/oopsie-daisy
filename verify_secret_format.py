#!/usr/bin/env python3
"""
Verify HMAC Secret Format and Encoding
"""

import hashlib
import binascii

def verify_secret_format():
    """Verify the exact format of the HMAC secret."""
    print("🔍 Verifying HMAC Secret Format")
    print("=" * 50)
    
    # The secret from your .env file
    secret = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
    
    print(f"📋 Secret: {secret}")
    print(f"📏 Length: {len(secret)} characters")
    print(f"🔢 Is hex: {all(c in '0123456789abcdef' for c in secret.lower())}")
    
    # Check for hidden characters
    print(f"📝 Raw bytes: {repr(secret)}")
    
    # Try to decode as hex
    try:
        decoded = binascii.unhexlify(secret)
        print(f"✅ Valid hex: {len(decoded)} bytes")
        print(f"🔐 Decoded: {decoded.hex()}")
    except Exception as e:
        print(f"❌ Invalid hex: {e}")
    
    # Check if it's a valid SHA256 hash
    if len(secret) == 64 and all(c in '0123456789abcdef' for c in secret.lower()):
        print("✅ Valid SHA256 hash format")
    else:
        print("❌ Not a valid SHA256 hash format")
    
    # Test HMAC generation
    test_data = "test"
    try:
        import hmac
        signature = hmac.new(
            secret.encode('utf-8'),
            test_data.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        print(f"✅ HMAC generation works: {signature[:16]}...")
    except Exception as e:
        print(f"❌ HMAC generation failed: {e}")
    
    print()
    print("💡 If the secret looks correct but HMAC still fails:")
    print("1. Check if the worker has been redeployed after setting the secret")
    print("2. Verify the secret in your wrangler.toml or Cloudflare dashboard")
    print("3. Check worker logs for exact error details")
    print("4. Try regenerating the secret")

if __name__ == "__main__":
    verify_secret_format()
