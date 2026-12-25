#!/usr/bin/env python3
# VERSION: 5
import ctypes
import ctypes.util
import os
import traceback

print("[*] hotd0g_xpc_test.py VERSION 5")
print("[*] uid=%d pid=%d" % (os.getuid(), os.getpid()))

objc = ctypes.CDLL(ctypes.util.find_library("objc") or "/usr/lib/libobjc.A.dylib")

id_t = ctypes.c_void_p
SEL = ctypes.c_void_p

objc.objc_getClass.restype = id_t
objc.objc_getClass.argtypes = [ctypes.c_char_p]
objc.sel_registerName.restype = SEL
objc.sel_registerName.argtypes = [ctypes.c_char_p]
objc.objc_msgSend.restype = id_t

def cls(name):
    return objc.objc_getClass(name.encode() if isinstance(name, str) else name)

def sel(name):
    return objc.sel_registerName(name.encode() if isinstance(name, str) else name)

def msg0(obj, selector):
    func = objc.objc_msgSend
    func.restype = id_t
    func.argtypes = [id_t, SEL]
    return func(obj, sel(selector))

def msg1(obj, selector, arg1):
    func = objc.objc_msgSend
    func.restype = id_t
    func.argtypes = [id_t, SEL, id_t]
    return func(obj, sel(selector), arg1)

def msg2_id_int(obj, selector, arg1, arg2_int):
    func = objc.objc_msgSend
    func.restype = id_t
    func.argtypes = [id_t, SEL, id_t, ctypes.c_uint64]
    return func(obj, sel(selector), arg1, arg2_int)

try:
    NSXPCConnection = cls("NSXPCConnection")
    NSString = cls("NSString")
    print("[+] classes ok")

    service = b"com.apple.siri.VoiceShortcuts.xpc"
    svc = msg1(NSString, "stringWithUTF8String:", ctypes.c_char_p(service))
    print("[+] NSString:", hex(svc or 0))

    # alloc trước
    inst = msg0(NSXPCConnection, "alloc")
    print("[+] alloc:", hex(inst or 0))

    # initWithMachServiceName:options:  (options = 0)
    conn = msg2_id_int(inst, "initWithMachServiceName:options:", svc, 0)
    print("[+] connection:", hex(conn or 0) if conn else "nil")

    if conn:
        msg0(conn, "resume")
        print("[+] resume called")
        proxy = msg0(conn, "remoteObjectProxy")
        print("[+] proxy:", hex(proxy or 0) if proxy else "nil")

except Exception:
    print("[-] exception:")
    traceback.print_exc()

print("[*] done")
