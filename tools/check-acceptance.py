#!/usr/bin/env python3
"""CPU-only acceptance checks. Explicit source/SDK/output paths; no game or GPU launch."""
from pathlib import Path
import argparse,subprocess,os,re,shutil,ctypes
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--sdl',type=Path,required=True);p.add_argument('--mingw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();S=a.native.resolve();D=a.sdl.resolve();T=a.mingw.resolve();O=a.output.resolve();repo=Path(__file__).resolve().parents[1]
if O.exists():raise SystemExit('Choose a new output folder; prior checks are preserved')
if shutil.disk_usage(O.anchor).free<20*1024**3:raise SystemExit('Need 20 GiB free')
class M(ctypes.Structure):_fields_=[('size',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(n,ctypes.c_uint64) for n in ('total','available','pt','pa','vt','va','ext')]
m=M();m.size=ctypes.sizeof(m)
if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) or m.available<8*1024**3:raise SystemExit('Need 8 GiB available RAM')
O.mkdir(parents=True);(O/'temp').mkdir()
for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(O/'temp')
os.environ['PYTHONPYCACHEPREFIX']=str(O/'cache');os.environ['PATH']=str(T/'bin')+os.pathsep+os.environ['PATH']
flags=['-std=c++20','-O2','-static','-ffunction-sections','-fdata-sections','-Wl,--gc-sections','-ffp-contract=off','-I'+str(S/'include'),'-I'+str(S/'src/b3replay'),'-I'+str(S/'src/b3gfx'),'-I'+str(D/'include')]
for name,extra,args in [('visibility',[S/'src/b3replay/stereo_frame.cpp'],[O/'results-hud.txt']),('menu_lifecycle',[S/'src/b3replay/glyphdraw.cpp'],[])]:
 exe=O/(name+'.exe');q=subprocess.run([str(T/'bin/g++.exe'),*flags,str(repo/'tests/acceptance'/(name+'.cpp')),*map(str,extra),'-o',str(exe)],cwd=O,capture_output=True,text=True);(O/(name+'-compile.log')).write_text(q.stdout+q.stderr,encoding='utf-8')
 if q.returncode:raise SystemExit(q.stdout+q.stderr)
 pe=subprocess.check_output([str(T/'bin/objdump.exe'),'-p',str(exe)],text=True)
 if {n.upper() for n in re.findall(r'DLL Name:\s*(\S+)',pe,re.I)}!={'KERNEL32.DLL','MSVCRT.DLL'}:raise SystemExit('Unexpected runtime imports')
 q=subprocess.run([str(exe),*map(str,args)],cwd=O,capture_output=True,text=True);(O/(name+'.log')).write_text(q.stdout+q.stderr,encoding='utf-8');print(q.stdout.strip())
 if q.returncode:raise SystemExit(q.returncode)
q=subprocess.run([str(T/'bin/g++.exe'),*flags,'-fsyntax-only',str(repo/'tests/acceptance/native_panel_syntax.cpp')],cwd=O,capture_output=True,text=True);(O/'native-panel-syntax.log').write_text(q.stdout+q.stderr,encoding='utf-8')
if q.returncode:raise SystemExit(q.stdout+q.stderr)
print('PASS CPU acceptance and native draw-adapter syntax; no runtime or hardware initialized')
