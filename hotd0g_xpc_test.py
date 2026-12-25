#!/usr/bin/env python3
# hotd0g_xpc_test.py — chỉ test connection, không grant
import ctypes
import ctypes.util
import os
import sys

# Thử load private frameworks (thường fail trong a-Shell/LibTerm)
def try_load(name):
    path = f"/System/Library/PrivateFrameworks/{name}.framework/{name}"
    try:
        return ctypes.CDLL(path)
    except OSError as e:
        print(f"[-] load {name}: {e}")
        return None

print("[*] uid=%d pid=%d" % (os.getuid(), os.getpid()))
print("[*] home=%s" % os.environ.get("HOME", "?"))

# 1. Thử load VoiceShortcuts / FileProvider
vs = try_load("VoiceShortcuts")
fp = try_load("FileProvider")
print("[*] VoiceShortcuts:", "loaded" if vs else "failed")
print("[*] FileProvider:", "loaded" if fp else "failed")

# 2. Thử gọi sandbox_extension_* (thường có trong libsystem)
try:
    lib = ctypes.CDLL(None)
    # chỉ kiểm tra symbol tồn tại
    consume = getattr(lib, "sandbox_extension_consume", None)
    print("[*] sandbox_extension_consume:", "found" if consume else "missing")
except Exception as e:
    print("[-] libsystem:", e)

# 3. Kiểm tra có thể tạo bookmark từ path trong container không
try:
    import Foundation
    url = Foundation.NSURL.fileURLWithPath_(os.environ.get("HOME", "/"))
    bm, err = url.bookmarkDataWithOptions_includingResourceValuesForKeys_relativeToURL_error_(
        0, None, None, None
    )
    print("[*] local bookmark:", "ok" if bm else "fail", err)
except Exception as e:
    print("[-] Foundation bookmark:", type(e).__name__, e)

print("[*] done — nếu load framework fail thì cần native shim hoặc cách khác")
