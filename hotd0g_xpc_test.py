#!/usr/bin/env python3
# VERSION: 3
import ctypes
import ctypes.util
import os

print("[*] hotd0g_xpc_test.py VERSION 3")
print("[*] uid=%d pid=%d" % (os.getuid(), os.getpid()))
print("[*] home=%s" % os.environ.get("HOME", "?"))

objc = ctypes.CDLL(ctypes.util.find_library("objc") or "/usr/lib/libobjc.A.dylib")
objc.objc_getClass.restype = ctypes.c_void_p
objc.objc_getClass.argtypes = [ctypes.c_char_p]

for name in [b"NSXPCConnection", b"NSString", b"NSXPCInterface", b"NSURL"]:
    c = objc.objc_getClass(name)
    print("%s: %s" % (name.decode(), hex(c) if c else "nil"))

print("[*] done")
