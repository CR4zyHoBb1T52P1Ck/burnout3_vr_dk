from pathlib import Path
import argparse,os,subprocess,ctypes,shutil,re
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--mingw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();S=a.native.resolve();T=a.mingw.resolve();O=a.output.resolve();repo=Path(__file__).resolve().parents[1]
if O.exists():raise SystemExit('Choose a new test output folder')
if shutil.disk_usage(O.anchor).free<20*1024**3:raise SystemExit('Need 20 GiB free')
class M(ctypes.Structure):_fields_=[('size',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(n,ctypes.c_uint64) for n in ('total','avail','pt','pa','vt','va','ext')]
m=M();m.size=ctypes.sizeof(m)
if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) or m.avail<8*1024**3:raise SystemExit('Need 8 GiB available RAM')
O.mkdir(parents=True);(O/'temp').mkdir()
for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(O/'temp')
os.environ['PYTHONPYCACHEPREFIX']=str(O/'cache');os.environ['PATH']=str(T/'bin')+os.pathsep+os.environ['PATH']
exe=O/'vr_cpu.exe';cmd=[str(T/'bin/g++.exe'),'-std=c++20','-O2','-static','-ffp-contract=off','-flto','-fwhole-program','-ffunction-sections','-fdata-sections','-Wl,--gc-sections','-I'+str(S/'src/b3replay'),'-I'+str(S/'include'),'-I'+str(S/'src/b3gfx'),str(repo/'tests/vr_cpu.cpp'),str(S/'src/b3replay/stereo_frame.cpp'),*[str(S/'src/native'/n) for n in ('input_keys.cpp','input_report.cpp','input_bindings.cpp')],'-o',str(exe)]
with (O/'compile.log').open('w') as log:subprocess.run(cmd,cwd=O,stdout=log,stderr=subprocess.STDOUT,check=True)
pe=subprocess.check_output([str(T/'bin/objdump.exe'),'-p',str(exe)],text=True);assert {n.upper() for n in re.findall(r'DLL Name:\s*(\S+)',pe,re.I)}=={'KERNEL32.DLL','MSVCRT.DLL'}
q=subprocess.run([str(exe)],cwd=O,capture_output=True,text=True);(O/'tests.log').write_text(q.stdout+q.stderr,encoding='utf-8');print('\n'.join(x for x in (q.stdout+q.stderr).splitlines() if x.startswith(('RESULT','FAIL'))));raise SystemExit(q.returncode)
