"""Keep the eight FDTD workers on separate performance cores on hybrid Windows CPUs.

Only the selected solver process is affected; no system power/CPU settings change.
https://learn.microsoft.com/windows/win32/api/winnt/ns-winnt-system_cpu_set_information
"""
import argparse,ctypes,json,os
from ctypes import wintypes


def physical_cores(kind='performance'):
    if os.name!='nt':return []
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    fn=k.GetSystemCpuSetInformation
    fn.argtypes=[ctypes.c_void_p,wintypes.ULONG,ctypes.POINTER(wintypes.ULONG),wintypes.HANDLE,wintypes.ULONG]
    fn.restype=wintypes.BOOL
    needed=wintypes.ULONG();fn(None,0,ctypes.byref(needed),None,0)
    buf=ctypes.create_string_buffer(needed.value)
    if not fn(buf,len(buf),ctypes.byref(needed),None,0):raise ctypes.WinError(ctypes.get_last_error())
    rows=[];offset=0
    while offset<needed.value:
        size=int.from_bytes(buf.raw[offset:offset+4],'little');record_type=int.from_bytes(buf.raw[offset+4:offset+8],'little')
        if size<20:raise RuntimeError('Unexpected CPU-set record size')
        if record_type==0:
            rows.append(dict(group=int.from_bytes(buf.raw[offset+12:offset+14],'little'),logical=buf.raw[offset+14],core=buf.raw[offset+15],efficiency=buf.raw[offset+18]))
        offset+=size
    classes={r['efficiency'] for r in rows}
    if len(classes)<2:return []
    best=max(classes) if kind=='performance' else min(classes);selected={}
    for r in rows:
        if r['efficiency']==best and r['group']==0:selected.setdefault(r['core'],r['logical'])
    return sorted(selected.values())


def pin(pid=None,threads=8,kind='performance'):
    cpus=physical_cores(kind)
    if len(cpus)<threads:return dict(applied=False,reason='No suitable hybrid-core set',detected=cpus)
    mask=sum(1<<n for n in cpus)
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.OpenProcess.restype=wintypes.HANDLE
    handle=k.OpenProcess(0x0200|0x0400,False,pid or os.getpid())
    if not handle:raise ctypes.WinError(ctypes.get_last_error())
    before=ctypes.c_size_t();system=ctypes.c_size_t()
    k.GetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.POINTER(ctypes.c_size_t),ctypes.POINTER(ctypes.c_size_t)]
    k.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t];k.SetProcessAffinityMask.restype=wintypes.BOOL
    k.CloseHandle.argtypes=[wintypes.HANDLE]
    try:
        if not k.GetProcessAffinityMask(handle,ctypes.byref(before),ctypes.byref(system)):raise ctypes.WinError(ctypes.get_last_error())
        if not k.SetProcessAffinityMask(handle,mask):raise ctypes.WinError(ctypes.get_last_error())
    finally:k.CloseHandle(handle)
    return dict(applied=True,pid=pid or os.getpid(),kind=kind,logical_cpus=cpus,previous_mask=before.value,mask=mask)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pid',type=int);p.add_argument('--kind',choices=['performance','efficiency'],default='performance');a=p.parse_args()
    print(json.dumps(pin(a.pid,kind=a.kind),indent=2))
