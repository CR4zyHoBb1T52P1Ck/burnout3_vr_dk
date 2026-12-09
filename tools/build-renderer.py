"""Build only the renderer from a patched Native 1.4.0 tree. Never launches it.
Use explicit output/SDL/toolchain paths. No downloads. Python 3.11+ on Windows.
"""
from pathlib import Path
import argparse,os,json,hashlib,subprocess,concurrent.futures,ctypes,shutil
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--sdl',type=Path,required=True);p.add_argument('--mingw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
S=a.native.resolve();D=a.sdl.resolve();TC=a.mingw.resolve();O=a.output.resolve();repo=Path(__file__).resolve().parents[1]
if O.exists():raise SystemExit('Choose a new output directory; existing outputs are preserved')
if O==S or S in O.parents:raise SystemExit('Output must be outside the native source tree')
if shutil.disk_usage(O.anchor).free<20*1024**3:raise SystemExit('Need 20 GiB free on output drive')
class Memory(ctypes.Structure):_fields_=[('size',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(n,ctypes.c_uint64) for n in ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
m=Memory();m.size=ctypes.sizeof(m)
if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) or m.available<8*1024**3:raise SystemExit('Need 8 GiB available RAM')
O.mkdir(parents=True);(O/'temp').mkdir();(O/'objects').mkdir();(O/'logs').mkdir()
for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(O/'temp')
os.environ['CCACHE_DISABLE']='1';os.environ['PATH']=str(TC/'bin')+os.pathsep+os.environ['PATH']
# Check source identity and patched files, without invoking or copying the generated game.
actual=subprocess.check_output(['git','-C',str(S),'rev-parse','HEAD'],text=True).strip()
if actual!='253c66565257a17f56d4b2ae57d8df56f0281635':raise SystemExit('Wrong native revision')
manifest=json.loads((repo/'patches/SOURCE-MANIFEST.json').read_text())
for entry in manifest['files']:
 text=(S/entry['path']).read_text(encoding='utf-8')
 if hashlib.sha256(text.encode()).hexdigest()!=entry['sha256_normalized']:raise SystemExit('Patched source differs: '+entry['path'])
identity=json.loads((D/'b3-xr-source.json').read_text())
if identity.get('source_commit')!='ac226f443d79aac0e02ce34d9ca3bfcf044a582a' or identity.get('patch_sha256')!=hashlib.sha256((repo/'patches/SDL-OpenXR.patch').read_bytes()).hexdigest():raise SystemExit('SDL source/repair identity differs')
version=O/'version.cpp';version.write_text('#include "b3report/version.h"\nnamespace b3port {const char* version(){return "1.4.0+253c6656-openxr-beta.1";}const char* build_date(){return __DATE__;}}\n')
units=json.loads((repo/'tools/renderer-units.json').read_text());objects=[]
flags=['-std=c++20','-O2','-DNDEBUG','-Wall','-Wextra','-ffp-contract=off','-DB3_OPENXR','-I'+str(S/'include'),'-I'+str(S/'src/b3gfx'),'-I'+str(S/'src/b3replay'),'-I'+str(D/'include')]
def compile_one(item):
 i,relative=item;source=version if relative.startswith('../') else S/relative
 obj=O/'objects'/(str(i)+'.o');tool='gcc.exe' if source.suffix=='.c' else 'g++.exe'
 opts=['-std=gnu11','-O2','-DNDEBUG','-w'] if source.suffix=='.c' else flags+(['-DB3REPLAY_LIBRARY'] if relative=='src/b3replay/main.cpp' else [])
 with (O/'logs'/(str(i)+'.log')).open('w') as log:subprocess.run([str(TC/'bin'/tool),*opts,'-c',str(source),'-o',str(obj)],cwd=S,stdout=log,stderr=subprocess.STDOUT,check=True)
 return obj
(O/'preflight.json').write_text(json.dumps({'temp':os.environ['TEMP'],'output':str(O),'source':str(S),'available_ram':m.available,'launch':False},indent=2))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:objects=list(pool.map(compile_one,enumerate(units)))
libs=['-lz','-lm','-lkernel32','-luser32','-lgdi32','-lwinmm','-limm32','-lole32','-loleaut32','-lversion','-luuid','-ladvapi32','-lsetupapi','-lshell32','-lhid','-lmincore','-ldinput8','-ldxguid','-lcfgmgr32']
args=['-shared','-static','-O2',*[str(o) for o in objects],str(D/'lib/libSDL3.a'),*libs,'-o',str(O/'b3render.dll')]
(O/'link.rsp').write_text('\n'.join('"'+x.replace('\\','/')+'"' for x in args)+'\n')
with (O/'logs/link.log').open('w') as log:subprocess.run([str(TC/'bin/g++.exe'),'@'+str(O/'link.rsp')],cwd=S,stdout=log,stderr=subprocess.STDOUT,check=True)
print('Built renderer only. No game/GPU/headset launch. Logs:',O/'logs')
