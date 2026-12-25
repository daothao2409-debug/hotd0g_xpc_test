#!/usr/bin/env python3
# VERSION: 4
import ctypes
import ctypes.util
import os
import sys
import traceback

print("[*] hotd0g_xpc_test.py VERSION 4")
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

def msg(obj, selector, *args):
    func = objc.objc_msgSend
    func.restype = id_t
    func.argtypes = [id_t, SEL] + [id_t] * len(args)
    return func(obj, sel(selector), *args)

try:
    NSXPCConnection = cls("NSXPCConnection")
    NSString = cls("NSString")
    print("[+] classes ok")

    service = b"com.apple.siri.VoiceShortcuts.xpc"
    svc = msg(NSString, "stringWithUTF8String:", ctypes.c_char_p(service))
    print("[+] NSString service created:", hex(svc or 0))

    # initWithMachServiceName:options:
    conn = msg(NSXPCConnection, "initWithMachServiceName:options:", svc, 0)
    print("[+] NSXPCConnection:", hex(conn or 0) if conn else "nil")

    if conn:
        msg(conn, "resume")
        print("[+] resume called")
        proxy = msg(conn, "remoteObjectProxy")
        print("[+] remoteObjectProxy:", hex(proxy or 0) if proxy else "nil")
    else:
        print("[-] connection is nil")

except Exception:
    print("[-] exception:")
    traceback.print_exc()

print("[*] done")
