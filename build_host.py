"""Build the private simulation executable from a user-provided Native checkout."""
import argparse, hashlib, os, platform, re, subprocess, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parent
REV = '253c66565257a17f56d4b2ae57d8df56f0281635'

def plan(src):
    def git(*args):
        return subprocess.check_output(['git','-C',str(src),*args],text=True).strip()
    if git('rev-parse','HEAD') != REV or git('status','--porcelain','-uno'):
        raise SystemExit('Use a clean Native checkout at '+REV)
    make = (src/'Makefile').read_text()
    def items(k):
        return re.search('^'+k+' := (.*)$',make,re.M)[1].split('$')[0].split()
    core = [src/p for p in ['tools/native/native_play.cpp','tools/native/gameview_native.cpp',
        *items('NATIVE_SRC'),*items('HOST_SRC'),*items('GAMEVIEW_SRC'),
        'gen/native/vu0/vu0_aot_gen.cpp','src/b3asset/chd_libchdr.c']]
    units = sorted((src/'gen/native/units').glob('*.cpp'))
    if len(core)!=58 or len(units)!=4961 or not all(p.is_file() for p in core+units):
        raise SystemExit('Incomplete Native checkout')
    return core,units

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('--jobs',type=int,choices=range(1,9),default=2)
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    src=a.source.resolve()
    core,units=plan(src)
    print('Source verified. 58 host sources + version + 4961 generated units.',flush=True)
    if a.check:return
    if sys.platform!='linux' or os.geteuid()==0:raise SystemExit('Use a regular Linux account')
    os.umask(0o077)
    host=ROOT/'native_play'
    pin=ROOT/'host.sha256'
    if host.exists() or pin.exists():raise SystemExit('Build in a fresh package')
    target=['--target=aarch64-linux-gnu']
    work=Path(tempfile.mkdtemp(prefix='host-build-',dir=ROOT.parent))
    print('Retain locally only. Work directory',work,flush=True)
    os.environ.update(TMPDIR=str(work),XDG_CACHE_HOME=str(work),CCACHE_DISABLE='1')
    ver=work/'version.cpp'
    ver.write_text('#include "b3report/version.h"\nnamespace b3port {const char* version(){return "1.4.0+253c6656-arm64";} const char* build_date(){return __DATE__;}}\n')
    common=[*target,'-O1','-fPIC','-mno-outline-atomics','-w','-ffile-prefix-map='+str(src)+'=/src/native']
    cpp=['clang++',*common,'-std=c++20','-ffp-contract=off','-ffunction-sections','-fdata-sections',
         '-fno-fast-math','-ftrivial-auto-var-init=zero','-fno-strict-aliasing','-fstrict-flex-arrays=0',
         '-fno-access-control','-fpermissive','-DB3_PS2_FLOAT=1','-DB3_BOUNCE_CANARY=1',
         '-DB3_HW_DEV=0','-DB3_NATIVE_FALLBACK=0','-DB3_VU0_INTERP=0','-I'+str(ROOT/'overlay')]
    cpp+=['-I'+str(src/p) for p in ['include','include/gtmath','src/native','gen/native/table','tests','tools/native','gen/native/include']]
    pch=work/'prelude.pch'
    subprocess.run([*cpp,'-x','c++-header',src/'gen/native/include/b3gen/prelude.h','-o',pch],check=True)
    def build(pair):
        i,f=pair
        opts=cpp.copy()
        if f.suffix=='.c':opts=['clang',*common,'-std=gnu11','-fvisibility=hidden']
        if f.name in ('vu0_unit.cpp','vu0_aot_gen.cpp'):opts+=['-frounding-math']
        if i>=59:opts+=['-include-pch',pch]
        obj=str(i)+'.o'
        subprocess.run([*opts,'-c',f,'-o',obj],cwd=work,check=True)
        return obj
    files=core+[ver]+units
    objects=[]
    with ThreadPoolExecutor(a.jobs) as pool:
        for start in range(0,len(files),40):
            objects.extend(pool.map(build,enumerate(files[start:start+40],start)))
            print(len(objects),'of',len(files),flush=True)
    subprocess.run(['clang++',*target,'-fuse-ld=lld','-pie','-Wl,--gc-sections,-z,now,-z,relro,-z,noexecstack,-z,defs,-z,max-page-size=65536',
                    *objects,'-lz','-lpthread','-ldl','-lrt','-lm','-o','native_play'],cwd=work,check=True)
    data=(work/'native_play').read_bytes()
    if data[:6]!=b'\x7fELF\x02\x01' or data[18:20]!=b'\xb7\x00':raise SystemExit('Expected ARM64 ELF')
    with host.open('xb') as out:out.write(data)
    host.chmod(0o700)
    with pin.open('x') as out:out.write(hashlib.sha256(data).hexdigest()+'\n')
    print('Built native_play and host.sha256. Keep them private.')

if __name__=='__main__':main()
