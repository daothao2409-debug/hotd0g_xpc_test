cat > hotd0g_xpc_test.py << 'EOF'
#!/usr/bin/env python3
# hotd0g_xpc_test.py v2 — test NSXPCConnection bằng objc runtime
import ctypes
import ctypes.util
import os
import sys
import time

objc = ctypes.CDLL(ctypes.util.find_library("objc") or "/usr/lib/libobjc.A.dylib")

id_t = ctypes.c_void_p
SEL = ctypes.c_void_p
Class = ctypes.c_void_p

objc.objc_getClass.restype = Class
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

print("[*] hotd0g_xpc_test.py v2")
print("[*] uid=%d pid=%d" % (os.getuid(), os.getpid()))
print("[*] home=%s" % os.environ.get("HOME", "?"))

NSXPCConnection = cls("NSXPCConnection")
if not NSXPCConnection:
    print("[-] NSXPCConnection class not found")
    sys.exit(1)

NSString = cls("NSString")
service = b"com.apple.siri.VoiceShortcuts.xpc"
svc_str = msg(NSString, "stringWithUTF8String:", ctypes.c_char_p(service))

conn = msg(NSXPCConnection, "initWithMachServiceName:options:", svc_str, 0)
if not conn:
    print("[-] failed to create NSXPCConnection")
    sys.exit(1)
print("[+] NSXPCConnection created")

# Thử set interface nếu có protocol
if hasattr(objc, "objc_getProtocol"):
    proto = objc.objc_getProtocol(b"VCVoiceShortcutManagerXPCInterface")
    if proto:
        iface = msg(cls("NSXPCInterface"), "interfaceWithProtocol:", proto)
        msg(conn, "setRemoteObjectInterface:", iface)
        print("[+] set remote interface")
    else:
        print("[!] protocol not found")

msg(conn, "resume")
print("[+] resume called")

proxy = msg(conn, "remoteObjectProxy")
print("[+] remoteObjectProxy:", "ok" if proxy else "nil")

print("[*] test done")
time.sleep(0.5)
EOF
