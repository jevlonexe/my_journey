import platform
import sys

def system_check():
    os_name = platform.system()
    py_version = sys.version.split([0])
    print(f" OS :{os_name} | Python: {py_version} | WSL2 Ready! ")

system_check()