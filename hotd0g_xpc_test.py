#!/usr/bin/env python3
# hotd0g_xpc_objc.py — test NSXPCConnection bằng objc runtime
import ctypes
import ctypes.util
import os
import sys

# --- Objective-C runtime ---
objc = ctypes.CDLL(ctypes.util.find_library("objc") or "/usr/lib/libobjc.A.dylib")

# Types
id_t = ctypes.c_void_p
SEL = ctypes.c_void_p
Class = ctypes.c_void_p

objc.objc_getClass.restype = Class
objc.objc_getClass.argtypes = [ctypes.c_char_p]
objc.sel_registerName.restype = SEL
objc.sel_registerName.argtypes = [ctypes.c_char_p]
objc.objc_msgSend.restype = id_t
objc.objc_msgSend.argtypes = [id_t, SEL]

def cls(name):
    return objc.objc_getClass(name.encode())

def sel(name):
    return objc.sel_registerName(name.encode())

def msg(obj, selector, *args):
    # simple version: only supports id/SEL style for now
    types = [id_t, SEL] + [id_t] * len(args)
    func = objc.objc_msgSend
    func.restype = id_t
    func.argtypes = types
    return func(obj, sel(selector), *args)

print("[*] uid=%d pid=%d" % (os.getuid(), os.getpid()))

# 1. Tạo NSXPCConnection
NSXPCConnection = cls("NSXPCConnection")
if not NSXPCConnection:
    print("[-] NSXPCConnection class not found")
    sys.exit(1)

service = b"com.apple.siri.VoiceShortcuts.xpc"
conn = msg(NSXPCConnection, "initWithMachServiceName:options:", 
           ctypes.c_void_p(ctypes.cast(ctypes.create_string_buffer(service), ctypes.c_void_p).value), 
           0)
# Cách đơn giản hơn: dùng NSString
NSString = cls("NSString")
svc_str = msg(NSString, "stringWithUTF8String:", ctypes.c_char_p(service))
conn = msg(NSXPCConnection, "initWithMachServiceName:options:", svc_str, 0)

if not conn:
    print("[-] failed to create NSXPCConnection")
    sys.exit(1)
print("[+] NSXPCConnection created:", hex(conn or 0))

# 2. Set remote interface (thử protocol có sẵn hoặc nil)
# Nhiều trường hợp cần set protocol trước khi resume
proto_name = b"VCVoiceShortcutManagerXPCInterface"
proto = objc.objc_getProtocol(proto_name) if hasattr(objc, "objc_getProtocol") else None
if proto:
    iface = msg(cls("NSXPCInterface"), "interfaceWithProtocol:", proto)
    msg(conn, "setRemoteObjectInterface:", iface)
    print("[+] set remote interface from protocol")
else:
    print("[!] protocol not found, continuing without explicit interface")

# 3. Resume
msg(conn, "resume")
print("[+] resume called")

# 4. Lấy remoteObjectProxy
proxy = msg(conn, "remoteObjectProxy")
print("[+] remoteObjectProxy:", hex(proxy or 0) if proxy else "nil")

# 5. Thử gọi method đơn giản (có thể fail vì thiếu completion block)
# getVoiceShortcutsWithCompletion: cần block, nên bỏ qua ở bản này
print("[*] connection test done")
print("[*] nếu proxy != nil thì XPC channel mở được từ Python")

# Giữ process một chút để xem log hệ thống (tùy chọn)
import time
time.sleep(1)
