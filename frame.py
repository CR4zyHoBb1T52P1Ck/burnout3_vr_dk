#!/usr/bin/env python3
"""Steam Frame standalone beta P210. Default action only reads files."""
import contextlib,io,argparse,hashlib,json,os,platform,re,shutil,stat,struct,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BIN=('native_play','libb3render.so','libSDL3.so.0')
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as stream:
  for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
 return h.hexdigest()
def read(f,pos,n):
 f.seek(pos)
 b=f.read(n)
 require(len(b)==n,'short read')
 return b
def u32(data,i):return int.from_bytes(data[i:i+4],'little')
def disc_extent156(f):
 p=read(f,32768,2048)
 require(p[:7]==b'\x01CD001\x01','Expected a 2048-byte sector ISO with a primary volume descriptor')
 def both(data,i,n):
  x=int.from_bytes(data[i:i+n],'little')
  require(x==int.from_bytes(data[i+n:i+2*n],'big'),'Inconsistent ISO volume metadata')
  return x
 require(both(p,128,2)==2048,'Unsupported ISO logical block size')
 end=both(p,80,4)*2048
 require(end>=17*2048 and f.seek(0,2)>=end,'Image shorter than the declared ISO volume')
 size=both(p,166,4)
 root=both(p,158,4)*2048
 require(0<size<=1048576 and root>=17*2048 and root+size<=end,'Invalid ISO root directory extent')
 directory=read(f,root,size)
 i=0
 while i<size:
  n=directory[i]
  if not n:i=(i//2048+1)*2048;continue
  require(n>=34 and i+n<=size and i%2048+n<=2048 and 33+directory[i+32]<=n,'Invalid ISO directory record')
  if directory[i+33:i+33+directory[i+32]] in (b'SLUS_210.50',b'SLUS_210.50;1'):
   length=both(directory,i+10,4)
   offset=both(directory,i+2,4)*2048
   require(length==4073816,'Unexpected USA executable size')
   require(offset>=17*2048 and offset+length<=end and not directory[i+25]&0x82,'Invalid USA executable extent')
   return offset,length
  i+=n
 raise ValueError('USA file absent')

def disc(f):
 offset,length=disc_extent156(f)
 h=14695981039346656037
 for x in read(f,offset,length):h=((h^x)*1099511628211)&0xffffffffffffffff
 require(h==0x790a7666929b62ea,'game fingerprint')

def arm(file):
 try:
  with file.open('rb') as stream:b=stream.read(64)
  return len(b)==64 and b[:7]==b'\x7fELF\x02\x01\x01' and b[16:20]==b'\x03\x00\xb7\x00'
 except OSError:return False
def checked(root,name):
 require(re.fullmatch(r'[a-zA-Z0-9_./-]+',name) and all(n not in ('','.','..') for n in name.split('/')),'Invalid package path')
 f=root/name
 require(f.resolve()==f and f.is_file() and f.stat().st_nlink==1,'Missing or linked package file '+name)
 return f
def mount152(path,writable=False):
 # Read flags only. Do not chmod, remount or load a library as a test.
 try:flags=os.statvfs(path).f_flag
 except (OSError,AttributeError):
  print('Mount flags unavailable. Execution policy unconfirmed.')
  return
 noexec=getattr(os,'ST_NOEXEC',0)
 readonly=getattr(os,'ST_RDONLY',0)
 if not noexec:print('Execution mount flag unavailable.')
 require(not flags&noexec,'Package code is on a noexec mount. Extract to a private executable filesystem.')
 if writable:require(not flags&readonly,'Package mount is read-only. Extract to a writable private directory.')

def verify(root,linux=True):
 m=checked(root,'manifest.json')
 require(m.stat().st_size<=65536 and digest(m)==MANIFEST,'Expected original P210 manifest')
 manifest=json.loads(m.read_text(encoding='utf8'))
 require(manifest['version']=='P210','Wrong manifest')
 for n in (*BIN[1:],'data/driver-profiles.txt','defaults/vr-settings.ini','defaults/camera-settings.json','defaults/spatial-hud-settings.json'):
  require(n in manifest['files'],'Missing manifest entry '+n)
 for name,h in manifest['files'].items():
  f=checked(root,name)
  require(digest(f)==h,'File mismatch '+name)
  if linux:require(not f.stat().st_mode&0o6022,'Unsafe file mode '+name)
 host=checked(root,'native_play')
 pin=checked(root,'host.sha256')
 require(pin.stat().st_size<=66 and pin.read_text().strip()==digest(host),'Local host hash mismatch')
 if linux:require(not (host.stat().st_mode|pin.stat().st_mode)&0o6022,'Unsafe host permissions')
 for n in BIN:require(arm(root/n),'Expected Linux ARM64 '+n)
 if linux:
  mount152(root,True)
  for path152 in BIN:mount152(root/path152)
  require(os.access(root/'native_play',os.X_OK),'Host needs executable permissions')
  require(not root.stat().st_mode&0o022,'Use a private directory without group or public write access')
  unexpected=[f.name for f in root.iterdir() if '.so' in f.name and f.name not in BIN]
  require(not unexpected,'Unexpected shared library in package directory')
 return manifest
# Read ELF64 dynamic version tables without executing any target code.
def versions(path,page=4096,host=False):
 require(path.is_file() and 0<page<=65536 and page&(page-1)==0,'Invalid file or unsupported page size')
 with path.open('rb') as f:
  length=os.fstat(f.fileno()).st_size
  def at(offset,fmt):
   size=struct.calcsize('<'+fmt)
   require(0<=offset<=length-size,'Truncated ELF record')
   return struct.unpack('<'+fmt,read(f,offset,size))
  ident,kind,cpu,ver,entry,off,_,_,size,stride,count=at(0,'16sHHIQQQIHHH')
  require(ident[:7]==b'\x7fELF\x02\x01\x01' and (kind,cpu,ver,size,stride)==(3,183,1,64,56) and 0<count<=256,'Incompatible Linux ARM64 library')
  headers=[at(off+i*stride,'IIQQQQQQ') for i in range(count)]
  loads=[h for h in headers if h[0]==1]
  dynamic=[h for h in headers if h[0]==2]
  require(loads and len(dynamic)==1,'Invalid ELF segments')
  for _,_,pos,addr,_,n,mem,align in loads:
   require(n<=mem and pos+n<=length and (addr-pos)%page==0,'Invalid load segment for device page size')
   require(align in (0,1) or (align&(align-1)==0 and (addr-pos)%align==0),'Invalid load alignment')
   require(addr+mem<=2**64,'Invalid load address range')
  if host:
   interps=[x for x in headers if x[0]==3]
   expected=b'/lib/ld-linux-aarch64.so.1'+bytes(1)
   require(len(interps)==1 and interps[0][5]==len(expected) and read(f,interps[0][2],len(expected))==expected,'Unexpected ARM64 host interpreter')
   require(any(x[1]&1 and x[3]<=entry<x[3]+x[5] for x in loads),'Host entry not in executable segment')
  def locate(addr,n):
   for h in loads:
    if 0<=addr-h[3]<=h[5]-n:return h[2]+addr-h[3]
   raise ValueError('ELF pointer outside file-backed segments')
  def row(addr,fmt):return at(locate(addr,struct.calcsize('<'+fmt)),fmt)
  h=dynamic[0]
  require(0<h[5]<=65536 and h[5]%16==0,'Invalid dynamic table size')
  require(h[5]<=h[6] and locate(h[3],h[5])==h[2],'Inconsistent dynamic segment mapping')
  tags={}
  for i in range(0,h[5],16):
   k,v=at(h[2]+i,'QQ')
   if not k:break
   tags.setdefault(k,[]).append(v)
  else:raise ValueError('Unterminated dynamic table')
  def one(k):
   require(len(tags.get(k,[]))==1,'Missing or repeated dynamic tag')
   return tags[k][0]
  base=one(5);size=one(10)
  require(0<size<=64*1024**2,'Invalid string table size')
  start=locate(base,size)
  def string(n):
   require(n<size,'Bad ELF string offset')
   data=read(f,start+n,min(256,size-n))
   require(b'\0' in data,'Invalid ELF string')
   return data.split(b'\0',1)[0].decode('ascii')
  needs={string(n):set() for n in tags.get(1,[])}
  defined=set()
  for kind,number in [(0x6ffffffe,0x6fffffff),(0x6ffffffc,0x6ffffffd)]:
   if kind not in tags and number not in tags:continue
   addr=one(kind);total=one(number)
   require(0<total<=512,'Invalid version count')
   budget=4096
   for i in range(total):
    if kind==0x6ffffffe:
     version,n,dep,aux,step=row(addr,'HHIII')
     key=string(dep)
     require(key in needs and version==1 and 0<n<=budget and aux>=16,'Invalid version requirement')
     budget-=n
     cursor=addr+aux
     for j in range(n):
      _,flags,_,name,advance=row(cursor,'IHHII')
      if not flags&2:needs[key].add(string(name))
      if j+1<n:require(advance>=16,'Broken version chain')
      cursor+=advance
    else:
     version,_,_,n,_,aux,step=row(addr,'HHHHIII')
     require(version==1 and n and aux>=20,'Invalid version definition')
     defined.add(string(row(addr+aux,'II')[0]))
    if i+1<total:require(step>=16,'Broken ELF version chain')
    addr+=step
  return dict(soname=string(one(14)) if 14 in tags else '',requires={k:sorted(v) for k,v in needs.items()},provides=sorted(defined))

MANIFEST='7f696c1666b4ca561fc0f1f9a3d180d48de0f8bcb00cc30fcf8a03fbfe2cf1df'
NEEDS={'libSDL3.so.0': ['SDL3_0.0.0'], 'libc.so.6': ['GLIBC_2.17', 'GLIBC_2.29'], 'libdl.so.2': ['GLIBC_2.17'], 'libgcc_s.so.1': ['GCC_3.0', 'GCC_4.2.0'], 'libm.so.6': ['GLIBC_2.17', 'GLIBC_2.27', 'GLIBC_2.29'], 'libpthread.so.0': ['GLIBC_2.17', 'GLIBC_2.30'], 'librt.so.1': ['GLIBC_2.17'], 'libstdc++.so.6': ['CXXABI_1.3', 'CXXABI_1.3.11', 'CXXABI_1.3.2', 'CXXABI_1.3.3', 'CXXABI_1.3.5', 'CXXABI_1.3.7', 'CXXABI_1.3.9', 'GLIBCXX_3.4', 'GLIBCXX_3.4.11', 'GLIBCXX_3.4.14', 'GLIBCXX_3.4.15', 'GLIBCXX_3.4.17', 'GLIBCXX_3.4.18', 'GLIBCXX_3.4.19', 'GLIBCXX_3.4.20', 'GLIBCXX_3.4.21', 'GLIBCXX_3.4.22', 'GLIBCXX_3.4.26', 'GLIBCXX_3.4.9'], 'libz.so.1': ['ZLIB_1.2.0', 'ZLIB_1.2.3.5']}
def provider(name,dirs,page):
 for d in dirs:
  candidate=d/name
  if not candidate.is_file():continue
  if not arm(candidate):continue
  data=versions(candidate,page)
  if data['soname']!=name:return 'unexpected library identity'
  missing=sorted(set(NEEDS.get(name,()))-set(data['provides']))
  if missing:return 'missing '+', '.join(missing)
  return ''
 return 'not found in checked directories'
def runtime_override(env):
 if env.get('XR_RUNTIME_JSON'):return Path(env['XR_RUNTIME_JSON'])
 home=Path(env.get('XDG_CONFIG_HOME') or str(Path.home()/'.config'))
 for name in ('active_runtime.aarch64.json','active_runtime.json'):
  f=home/'openxr/1'/name
  if f.is_absolute() and f.is_file():return f.resolve()
 return None
def runtime_dependencies153(meta,paths,page):
 # Static hints only. Private RUNPATHs, the loader cache and vendor layers can differ.
 # Never follow paths supplied in DT_NEEDED. Restrict lookups to package dependencies.
 counts=dict(checked=0,compatible=0,unresolved=0,unreviewed=0)
 warnings={}
 for name,needed in meta['requires'].items():
  if name not in NEEDS:
   counts['unreviewed']+=1
   continue
  counts['checked']+=1
  try:
   found=next((d/name for d in paths if arm(d/name)),None)
   if found is None:
    counts['unresolved']+=1
    continue
   current=versions(found,page)
   if current['soname']!=name:warnings[name]='library identity differs'
   elif not set(needed).issubset(current['provides']):warnings[name]='version requirements not met'
   else:counts['compatible']+=1
  except (ValueError,OSError,struct.error):
   warnings[name]='metadata unavailable'
 return dict(**counts,warnings=warnings)
def manifest153(path):
 def unique(fields):
  result=dict(fields)
  require(len(fields)==len(result),'Duplicate OpenXR manifest field')
  return result
 with path.open('rb') as src:
  data=src.read(1024*1024+1)
 require(len(data)<=1024*1024,'OpenXR manifest too large')
 try:doc=json.loads(data.decode('utf-8-sig'),object_pairs_hook=unique)
 except (RecursionError,UnicodeError,json.JSONDecodeError):
  raise ValueError('Malformed OpenXR manifest') from None
 require(isinstance(doc,dict) and isinstance(doc.get('runtime'),dict),'Missing OpenXR runtime metadata')
 return doc

def runtime_report(env,paths,page):
 path=runtime_override(env)
 if path is None:return 'Runtime selection left to the system OpenXR loader'
 require(path.is_absolute() and path.is_file() and path.stat().st_size<=1024*1024,'Missing or invalid OpenXR manifest override')
 doc=manifest153(path)
 raw=doc['runtime']['library_path']
 require(isinstance(raw,str) and raw.strip() and '\0' not in raw,'Invalid OpenXR library_path')
 if '/' not in raw:
  if not any((d/raw).is_file() for d in paths):return 'OpenXR runtime uses loader name lookup, location unconfirmed'
  lib=next(d/raw for d in paths if (d/raw).is_file())
 else:lib=path.parent/raw
 require(arm(lib),'Runtime library unavailable or wrong architecture')
 mount152(lib)
 meta=versions(lib,page)
 print('OpenXR direct dependencies in checked directories (advisory)',json.dumps(runtime_dependencies153(meta,paths,page),sort_keys=True))
 return 'Selected OpenXR runtime library has an ARM64 header'
def check_platform(root,manifest,env):
 require(sys.platform=='linux' and platform.machine().lower() in ('aarch64','arm64') and struct.calcsize('P')==8,'Requires 64-bit ARM Linux')
 require(':' not in str(root) and '\n' not in str(root),'Unsupported library directory')
 require(arm(Path('/lib/ld-linux-aarch64.so.1')),'ARM64 system loader not found')
 paths=[Path(p) for p in env.get('LD_LIBRARY_PATH','').split(':') if p.startswith('/')]
 paths += [Path(d) for d in ('/lib/aarch64-linux-gnu','/usr/lib/aarch64-linux-gnu','/usr/lib64','/lib64','/usr/lib','/lib')]
 # Hints only. A loader cache or vendor runtime can expose additional paths.
 names=set(manifest['system'])|{'libopenxr_loader.so.1','libvulkan.so.1','libX11.so.6'}
 if not any(arm(d/'libasound.so.2') for d in paths):print('ALSA library not found in common locations. Audio may be unavailable.')
 page=os.sysconf('SC_PAGE_SIZE')
 print('Memory page size',page)
 for n in BIN:versions(root/n,page,host=n=='native_play')
 require(set(manifest['system'])==set(NEEDS)-{'libSDL3.so.0'},'Unexpected system dependencies')
 problems=[]
 for name in sorted(names|{'libSDL3.so.0'}):
  try:problem=provider(name,[root] if name=='libSDL3.so.0' else [root,*paths],page)
  except (ValueError,OSError):problem='unreadable or incompatible ELF metadata'
  if problem:problems.append(name+' '+problem)
 runtime=runtime_report(env,[root,*paths],page)
 print(runtime)
 if 'location unconfirmed' in runtime:problems.append('Explicit OpenXR runtime library unresolved')
 return problems
RENDERERS={'baseline':('libb3render.so','6e5cc96e0633b072c2177a9c52cec1bdf4cd6a3bebfa1df06833c2720e61b5a0'),
 'p147':('trial147/libb3render.so','fdb66578952fa785ebc92369419bd388053454296f1dd90431b0f24f17f22fa8')}
def trial(root,page,linux=True):
 name,h=RENDERERS['p147']
 path=checked(root,name)
 require(path.stat().st_size==8259176 and digest(path)==h,'Incorrect P147 renderer')
 if linux:
  mount152(path)
  require(not path.parent.stat().st_mode&0o022 and not path.stat().st_mode&0o6022,'Unsafe P147 permissions')
 require(set(path.parent.iterdir())=={path},'Use an isolated P147 directory')
 a,b=versions(root/BIN[1],page),versions(path,page)
 require(a==b,'Different renderer library requirements')
 return path
def record(state,renderer,mode):
 with (state/'selection148.json').open('x',encoding='ascii') as out:
  json.dump(dict(renderer=renderer,sha256=RENDERERS[renderer][1],mode=mode),out)
def selection(folder):
 path=folder/'selection148.json'
 if not path.exists() and not path.is_symlink():return None
 require(not path.is_symlink() and path.is_file() and path.stat().st_size<=512,'Invalid selection file')
 def unique152(items):
  out=dict(items)
  require(len(out)==len(items),'Duplicate selection field')
  return out
 with path.open('rb') as file:
  before=os.fstat(file.fileno())
  raw=file.read(513)
  after=os.fstat(file.fileno())
 require(before.st_nlink==1 and before.st_size==len(raw)<=512 and after.st_size==len(raw) and before.st_mtime_ns==after.st_mtime_ns and os.path.samestat(after,path.stat()),'Changed or linked selection file')
 d=json.loads(raw.decode('ascii'),object_pairs_hook=unique152)
 require(isinstance(d,dict) and isinstance(d.get('renderer'),str) and d['renderer'] in RENDERERS,'Unknown renderer')
 name=d['renderer']
 require(d.get('sha256')==RENDERERS[name][1] and d.get('mode') in ('normal','history','adaptive','reuse-off'),'Invalid selection')
 return dict(renderer=name,mode=d['mode'])
def configuration(root,state,iso,old,driver_hash,renderer='baseline'):
 require(state.parent==root and state.name.startswith('private-'),'Unexpected session directory')
 require(iso.is_absolute() and state not in iso.parents,'Invalid disc location')
 env={k:v for k,v in old.items() if not k.startswith(('B3','SDL_','LD_PRELOAD','LD_AUDIT'))}
 libdirs=[d for d in old.get('LD_LIBRARY_PATH','').split(':') if d.startswith('/')]
 # Preserve discovery of an existing per-user OpenXR runtime after XDG isolation.
 xr=runtime_override(old)
 if xr is not None:env['XR_RUNTIME_JSON']=str(xr)
 env.update(LD_LIBRARY_PATH=':'.join([str(root)]+libdirs),
  B3PORT_USER_DIR=str(state/'native'),B3NATIVE_SAVES_ROOT=str(state/'native/saves'),
  B3_FRAME_PREVIEW_ROOT=str(state),B3_XR_HUD_LAYOUTS=str(state/'vr/hud-layouts.txt'),
  B3_XR_DRIVER_PROFILES=str(root/'data/driver-profiles.txt'),B3_XR_DRIVER_PROFILES_SHA256=driver_hash,
  B3NATIVE_MAX_VBLANKS='0',B3NATIVE_STALL_S='0',B3_WHEEL_MANAGER='0',B3_INPUT_GUARDED='0',
  B3_HD_CACHE_DIR=str(state/'cache/hd'),B3_WARM_CACHE=str(state/'cache/warm/game.txt'),B3_VR_SPATIAL_MENU='1',
  XDG_DATA_HOME=str(state/'data'),XDG_CONFIG_HOME=str(state/'config'),XDG_CACHE_HOME=str(state/'cache'),
  XDG_STATE_HOME=str(state/'state'),MESA_SHADER_CACHE_DIR=str(state/'cache/mesa'),
  __GL_SHADER_DISK_CACHE_PATH=str(state/'cache/gl'),
  TMPDIR=str(state/'tmp'),TEMP=str(state/'tmp'),TMP=str(state/'tmp'))
 render='--openxr --xr-spatial-hud --xr-hud on --xr-camera native --xr-car-visible on --xr-horizon-lock on'
 args=[str(root/'native_play'),'--game',str(iso),'--saves',env['B3NATIVE_SAVES_ROOT'],
       '--render-lib',str(root/RENDERERS[renderer][0]),'--render-args',render,
       '--mods-dir',str(state/'mods'),'--log',str(state/'logs/native.log')]
 return args,env
stages='begin_wait targets_history image_acquire eye0_encode eye1_encode rear_encode panel_encode submit_fence_wait xr_end mirror_encode'.split()
meta='n content upscale rear eye0 eye1 camera native scene composition_samples mirror capture_depth depth_view adaptive rear_w rear_h car paused focused editing cinematic crashed'.split()
split='submit_associate fence_wait retire post_present other_recording'.split()
number=r'[0-9]{1,12}\.[0-9]{1,9}'
def checked_records(lines):
 pending=None
 for line in lines:
  require(len(line)<65536,'oversized line')
  tags=re.findall(r'\[b3xr-(cpu|split111|rear110|history115)\]',line)
  if not tags:yield line;continue
  require(len(tags)==1,'multiple telemetry records')
  tag=tags[0]
  body=line.partition('[b3xr-'+tag+']')[2].strip()
  if tag=='cpu':
   if not body.startswith('n='):
    raise ValueError('malformed timing header')
   require(pending is None,'incomplete timing window')
   keys,sep,data=body.partition('; CPU wall ms mean/p95: ')
   require(sep and [a.partition('=')[0] for a in keys.split()]==meta,'unexpected CPU fields')
   d=dict(x.partition('=')[::2] for x in keys.split())
   for k,v in d.items():
    pattern=r'[1-9]\d{0,5}x[1-9]\d{0,5}' if k in ('eye0','eye1') else r'-?[0-9]{1,20}'
    require(re.fullmatch(pattern,v),'invalid metadata')
   require(d['n']=='240' and d['rear'] in ('0','1'),'bad CPU window')
   require(re.fullmatch(' '.join(k+' '+number+'/'+number for k in stages),data.partition(';')[0]),'invalid stage timings')
   rear=d['rear']=='1'
   pending='split111'
  elif tag=='split111':
   require(pending==tag,'duplicate or unexpected split')
   require(re.fullmatch('n=240 '+' '.join(k+'='+number for k in split),body),'invalid split')
   pending='rear110' if rear else None
  elif tag=='rear110':
   require(pending==tag and re.fullmatch(r'fresh=[0-9]{1,3} reused=[0-9]{1,3} adaptive=[01](?: pressure177=(?:[0-9]|10))?',body),'bad rear counters')
   pending=None
  else:
   names='n valid continuous seed failed gap cut resources invalid'.split()
   match=re.fullmatch(' '.join(k+r'=([0-9]{1,3})' for k in names)+'; CPU only',body)
   require(match,'malformed history window')
   n,v,c,s,f,g,cut,r,i=map(int,match.groups())
   require(n==240 and c+s+f==n and c+s<=v<=n and n-v<=i<=n-c and max(g,cut,r)<=n-c,'impossible history counters')
  yield line
 require(pending is None,'truncated timing window')

def diagnostics(env,mode):
 for key in ('B3_XR_TEMPORAL_AUDIT','B3_XR_REAR_ADAPTIVE','B3_XR_COMMAND_REUSE'):
  env.pop(key,None)
 if mode=='history':env['B3_XR_TEMPORAL_AUDIT']='1'
 elif mode=='adaptive':env['B3_XR_REAR_ADAPTIVE']='1'
 elif mode=='reuse-off':env['B3_XR_COMMAND_REUSE']='0'
 else:require(mode=='normal','unsupported diagnostic mode')

HITCH=stages+['post_present','other_recording']
BINS='consistent reset rejected invalid_clip outside unknown occluded mismatch'.split()
metric=r'([0-9]{1,10}\.[0-9]{3})'
stall=re.compile('total_ms='+metric+r' largest=([a-z0-9_]{1,32}) largest_ms='+metric+
 r' camera=(-?[0-9]{1,10}) native=(-?[0-9]{1,10}) content=([0-9]{1,10}) suppressed=([0-9]{1,10}) stages='+
 '/'.join([metric]*12)+'; CPU wall times, not GPU timestamps')
eye_record=re.compile(r'frame=([0-9]{1,20}) eye=([01]) size=([0-9]{1,5})x([0-9]{1,5}) '+
 ' '.join(name+r'=([0-9]{1,10})' for name in BINS)+'; exact depth only, not dense/DLSS')
UPSCALE=re.compile(r'requested=(-?[0-9]{1,10}) effective=([0-4]) content=([0-3]) reason=(native|active|no-eyes|pipelines-unavailable|invalid-extent|allocation-failed|allocation-latched) epoch=([0-9]{1,10}) samples=([0-9]{1,3}) composition_samples=([0-9]{1,3}) eye0=([0-9]{1,6})x([0-9]{1,6})->([0-9]{1,6})x([0-9]{1,6}) eye1=([0-9]{1,6})x([0-9]{1,6})->([0-9]{1,6})x([0-9]{1,6}); native HUD, no frame generation')
class Recovery151:
 keys='frames uncommitted skipped empty panel cut clock gap miss depth_prior colour_off colour_failed colour_seed colour_prior'.split()
 runs='stereo_uncommitted other_uncommitted lost_peak lost_tail miss_peak miss_tail colour_peak colour_tail'.split()
 def __init__(self):
  self.pending=None
  self.count=0
  self.totals=dict.fromkeys(self.keys+self.runs[:2],0)
  self.peaks=dict.fromkeys(('lost','miss','colour'),0)
  self.tails=self.peaks.copy()
 def observe(self,tag,body):
  fields=self.keys if tag=='recovery139' else self.runs
  m=re.fullmatch(' '.join(k+r'=([0-9]{1,10})' for k in fields),body)
  require(m,'malformed recovery counters')
  values=list(map(int,m.groups()))
  require(max(values)<2**32,'recovery counter overflow')
  d=dict(zip(fields,values))
  if tag=='recovery139':
   require(self.pending is None,'missing streak companion')
   committed=d['frames']-d['uncommitted']
   require(d['frames'] and sum(values[2:10])==committed==sum(values[10:]) and d['colour_prior']<=d['depth_prior'],'invalid history partition')
   self.pending=d
   return
  p=self.pending
  require(p is not None and d['stereo_uncommitted']+d['other_uncommitted']==p['uncommitted'],'unpaired or inconsistent streak')
  for name,hits in [('lost',d['stereo_uncommitted']),('miss',p['miss']),('colour',p['colour_failed'])]:
   peak,tail=d[name+'_peak'],d[name+'_tail']
   # A new window retains the previous tail. IDs may skip, resetting the run.
   require(tail<=peak and bool(peak)==bool(hits) and peak<=hits+self.tails[name],'impossible history streak')
   require(tail<=hits or (hits==p['frames'] and tail==min(2**32-1,self.tails[name]+hits)),'impossible carried tail')
   self.peaks[name]=max(peak,self.peaks[name])
   self.tails[name]=tail
  for key in self.totals:self.totals[key]+=p[key] if key in p else d[key]
  self.count+=1
  self.pending=None
 def finish(self):
  require(self.pending is None,'truncated recovery window')
  if not self.count:return None
  t=self.totals
  committed=t['frames']-t['uncommitted']
  def pct(a,b):return round(100*a/b,5) if b else None
  return dict(windows=self.count,totals=t,committed=committed,longest=self.peaks,at_last_report=self.tails,
    stereo_commit_pct=pct(committed,committed+t['stereo_uncommitted']),
    eligible_depth_hit_pct=pct(t['depth_prior'],t['depth_prior']+t['miss']),
    attempted_colour_complete_pct=pct(t['colour_prior']+t['colour_seed'],committed-t['colour_off']))

class Lab152:
 # Different logging clocks. Validate overlaps only, never infer missing frames.
 prefix=r'frame=([0-9]{1,20}) camera=(-?[0-9]{1,10}) mode=([12]) '
 fields={'pair98':'motion colour sample hud_present'.split(),'cost104':'combined pair rear mirror submit'.split()}
 def __init__(self):
  self.last={}
  self.groups={}
  self.overlaps=0
 def observe(self,tag,body):
  pair=tag=='pair98'
  pattern=self.prefix+(r'coverage=([01]) ' if pair else '')+r'patch=([01])'
  pattern+=''.join(' '+k+r'_ms=([0-9]{1,12}\.[0-9]{4})' for k in self.fields[tag])
  m=re.fullmatch(pattern+(' CPU recording only' if pair else ' CPU stages only'),body)
  require(m,'invalid diagnostic timing')
  f,c,mode=map(int,m.groups()[:3])
  require(f<2**64 and -2**31<=c<2**31 and (tag not in self.last or f>self.last[tag][0]),'invalid diagnostic frame')
  patch=int(m[5 if pair else 4])
  covered=int(m[4]) if pair else None
  require(not patch or (mode==2 and covered!=0),'impossible diagnostic patch')
  values=[int(x.replace('.','')) for x in m.groups()[5 if pair else 4:]]
  if pair and mode==1:require(not any(values[1:]),'unexpected late recording cost')
  if not pair:require(sum(values[2:])<=values[0]+2,'invalid combined time')
  marker=(f,c,mode,patch,sum(values) if pair else values[1])
  other=self.last.get('cost104' if pair else 'pair98')
  if other and other[0]==f:
   require(other[:4]==marker[:4] and abs(other[4]-marker[4])<=2,'inconsistent diagnostic overlap')
   self.overlaps+=1
  self.last[tag]=marker
  key=(tag,c,mode,patch,covered)
  require(key in self.groups or len(self.groups)<256,'too many timing groups')
  g=self.groups.setdefault(key,dict(source=tag,camera=c,mode=mode,patch=patch,coverage=covered,reports=0,total={},peak_ms={}))
  g['reports']+=1
  for k,v in zip(self.fields[tag],values):
   g['total'][k]=g['total'].get(k,0)+v
   g['peak_ms'][k]=max(g['peak_ms'].get(k,0),v/10000)
 def finish(self):
  if not self.groups:return None
  rows=[]
  for g in self.groups.values():
   row=g.copy()
   row['mean_ms']={k:round(v/(10000*g['reports']),6) for k,v in row.pop('total').items()}
   rows.append(row)
  return dict(overlapping_reports=self.overlaps,groups=rows,sampled_cpu_only=True)

class Colour152:
 # The native patch is a 32x32 diagnostic crop. All eight records are required.
 tags=('material98','material98','early97')*2+('pair99','pair99')
 num=r'([0-9]{1,20})'
 decimal=r'(-?[0-9]{1,6}\.[0-9]{6})'
 formats={
  'material98':re.compile('frame='+num+' context='+num+' epoch='+num+r' eye=([01]) patch=([0-8]) family=(track|car) accepted=(\d{1,4}) invalid=(\d{1,4}) high=(\d{1,4}) ratio_valid=([01]) delta_ev=(-?\d{1,3}\.\d{5})'),
  'early97':re.compile('frame='+num+r' eye=([01]) patch=([0-8]) track=(\d{1,4}) car=(\d{1,4}) over_one=(\d{1,4}) invalid=(\d{1,4}) raw_mean='+decimal+' scene_mean='+decimal+' exposure_verified=0'),
  'pair99':re.compile('frame='+num+r' region=([0-8]) material=(track|car) samples=(\d{1,4})/(\d{1,4}) median_ev=(-?\d{1,2}\.\d{2})/(-?\d{1,2}\.\d{2}) usable=([01]) divergent=([01]) exposure_verified=0')}
 def __init__(self):
  self.last=-1
  self.i=0
  self.samples=0
  self.inconsistent=0
  self.groups={}
 def observe(self,tag,body):
  i=self.i
  require(tag==self.tags[i],'missing or unordered colour record')
  m=self.formats[tag].fullmatch(body)
  require(m,'malformed colour record')
  f=int(m[1])
  if i==0:
   require(self.last<f<2**64,'unordered colour frame')
   self.last=f
   self.ctx=int(m[2]),int(m[3])
   require(max(self.ctx)<2**64,'colour identity overflow')
   self.patch=int(m[5])
   self.family={}
   self.legacy=False
  require(f==self.last,'mixed colour frames')
  eye=i//3
  kind=('track','car')[i%3] if i<6 and i%3<2 else ('track' if i==6 else 'car')
  if tag=='material98':
   require((int(m[2]),int(m[3]))==self.ctx and (int(m[4]),int(m[5]),m[6])==(eye,self.patch,kind),'mixed material identity')
   n,b,h,v=map(int,m.groups()[6:10])
   ev=float(m[11])
   require(n+b<=1024 and h<=n and (n>=64 and not b if v else ev==0),'invalid material counts')
   self.family[eye,kind]=n,b,h,v
  elif tag=='early97':
   require((int(m[2]),int(m[3]))==(eye,self.patch),'mixed eye identity')
   t,c,h,b=map(int,m.groups()[3:7])
   l,r=self.family[eye,'track'],self.family[eye,'car']
   require(t+c+b<=1024 and l[0]+r[0]+l[1]+r[1]==t+c+b and h<=t+c,'invalid eye totals')
   # Older renderers added negative samples to aggregate means. Quarantine them.
   require(l[0]<=t<=l[0]+l[1] and r[0]<=c<=r[0]+r[1] and 0<=h-l[2]-r[2]<=l[1]+r[1]-b,'inconsistent eye counters')
   if b!=l[1]+r[1]:self.legacy=True
   if min(float(m[8]),float(m[9]))<0:self.legacy=True
  else:
   require((int(m[2]),m[3])==(self.patch,kind),'mixed stereo material')
   a,b=int(m[4]),int(m[5])
   x,y=float(m[6]),float(m[7])
   usable,div=int(m[8]),int(m[9])
   l,r=self.family[0,kind],self.family[1,kind]
   require(a<=l[0] and b<=r[0] and usable==int(min(a,b)>=64 and not(l[1]+r[1])),'invalid ratio counts')
   require(max(abs(x),abs(y))<=8 and (4*x).is_integer() and (4*y).is_integer() and
           (l[3] and r[3] if usable else x==y==0) and div==int(usable and abs(x-y)>.5),'invalid median evidence')
   g=self.groups.setdefault(str(self.patch)+'/'+kind,dict(usable=0,insufficient=0,quarantined=0,divergent=0,max_gap_ev=None,worst_frame=None))
   if self.legacy:g['quarantined']+=1
   elif not usable:g['insufficient']+=1
   else:
    g['usable']+=1
    g['divergent']+=div
    if g['max_gap_ev'] is None or abs(x-y)>g['max_gap_ev']:
     g.update(max_gap_ev=abs(x-y),worst_frame=f)
   if i==7:
    self.samples+=1
    self.inconsistent+=int(self.legacy)
  self.i=(i+1)%8
 def finish(self):
  require(self.i==0,'truncated stereo colour sample')
  if not self.samples:return None
  return dict(samples=self.samples,quarantined_samples=self.inconsistent,by_region_material=self.groups,exposure_verified=False)

class Vehicles154:
 keys='seen untagged_or_ambiguous duplicate lease pose history jump capture race_packets traffic_packets'.split()
 fmt=re.compile(r'frame=([0-9]{1,20}) eye=([01]) '+' '.join(k+r'=([0-9]{1,5})' for k in keys))
 def __init__(self):
  self.version=None
  self.last=-1
  self.left=None
  self.packet_pair=None
  self.pairs=self.empty=self.one_eye=self.both=0
  self.totals=[dict.fromkeys(self.keys,0) for _ in range(2)]
  self.worst=None
 def observe(self,name,body):
  require(self.version in (None,name),'mixed vehicle formats')
  self.version=name
  m=self.fmt.fullmatch(body)
  require(m,'invalid vehicle format')
  f,e,*values=map(int,m.groups())
  require(self.last<f<2**64,'unordered vehicle frames')
  require(sum(values[1:])==values[0]<=32768 and sum(values[-2:])<=4096,'invalid vehicle counts')
  if e==0:
   require(self.left is None,'duplicate left vehicle record')
   self.left=f,values
   return
  require(self.left is not None and self.left[0]==f,'unpaired vehicle record')
  a,b=self.left[1],values
  self.left=None
  self.last=f
  self.pairs+=1
  for total,row in zip(self.totals,(a,b)):
   for k,v in zip(self.keys,row):total[k]+=v
  x,y=sum(a[-2:]),sum(b[-2:])
  self.packet_pair=(x,y)
  self.empty+=int(not a[0] and not b[0])
  self.one_eye+=int(bool(x)!=bool(y))
  self.both+=int(bool(x) and bool(y))
  if a[0] and b[0]:
   gap=round(100*abs(x/a[0]-y/b[0]),5)
   if self.worst is None or gap>self.worst['gap_pp']:
    self.worst=dict(frame=f,gap_pp=gap,seen=[a[0],b[0]],scheduled=[x,y])
 def finish(self):
  require(self.left is None,'incomplete vehicle pair')
  if not self.version:return None
  eyes=[]
  for t in self.totals:
   count=t['traffic_packets']+t['race_packets']
   eyes.append(dict(**t,scheduled_pct=round(100*count/t['seen'],5) if t['seen'] else None))
  return dict(format=self.version,preparation_confirmed=self.version=='vehicle154',sampled_pairs=self.pairs,
    neither_eye_saw_vehicles=self.empty,one_eye_scheduled=self.one_eye,both_eyes_scheduled=self.both,
    max_scheduled_gap=self.worst,eyes=eyes,submission_confirmed=False,pixel_coverage_confirmed=False)

class Evidence:
 def upscale(self,body):
  if not body.startswith('requested='):
   if body.startswith('allocation failed;'):self.alloc_errors+=1
   return
  m=UPSCALE.fullmatch(body)
  require(m,'malformed resolution record')
  requested,effective,content=map(int,m.groups()[:3])
  reason=m[4]
  epoch,samples,composition,*dims=map(int,m.groups()[4:])
  stereo=content in (2,3)
  require((reason!='no-eyes')==stereo,'presentation and upscale mismatch')
  require((reason=='active')==bool(effective) and (not effective or effective==requested),'invalid effective quality')
  if stereo:
   require((reason=='native')==(requested not in range(1,5)),'invalid native selection')
   if reason not in ('active','native'):self.fallbacks+=1
  if reason=='active':
   for w,h,x,y in (dims[:4],dims[4:]):
    require(0<w<=x<=16384 and 0<h<=y<=16384,'invalid upscale extent')
  self.upscale_count+=1
  self.reasons[reason]=self.reasons.get(reason,0)+1
  self.latest=dict(requested=requested,effective=effective,reason=reason,content=content,
                   epoch=epoch,samples=samples,composition_samples=composition,eye0=dims[:4],eye1=dims[4:])
  if stereo:
   self.last_stereo=self.latest
   self.modes.add(requested)
   require(len(self.modes)<=16,'too many requested quality modes')

 def __init__(self):
  self.pool=dict(samples=0,observed_intervals=0,counter_breaks=0,max_denied_delta=0,delta=dict.fromkeys('created reused cut_transfers denied evicted'.split(),0))
  self.alloc_errors=self.upscale_count=self.fallbacks=0
  self.latest=self.last_stereo=None
  self.reasons={}
  self.modes=set()
  self.hitches={}
  self.suppressed=0
  self.coverage={}
  self.left=None
  self.last=None
  self.lab=False
  self.vehicles=Vehicles154()
  self.coincidence=dict(coverage_pairs=0,matched_frames=0,one_eye_scheduled=0,both_scheduled=0,neither_scheduled=0,worst_gap=None,vehicle_pixel_attribution=False)
  self.timing=Lab152()
  self.colour=Colour152()
  self.recovery=Recovery151()
  self.depth_states=[]
  self.transitions=0
  self.matrix={}
 def hitch(self,body):
  m=stall.fullmatch(body)
  require(m,'malformed hitch record')
  total,key,maximum,camera,native,content,hidden,*raw=m.groups()
  values=list(map(float,raw))
  total=float(total)
  require(key in HITCH and total>=50 and abs(sum(values)-total)<=.00651 and
          float(maximum)==max(values)==values[HITCH.index(key)],'inconsistent hitch timing')
  self.suppressed+=int(hidden)
  group=(camera,native,content)
  require(group in self.hitches or len(self.hitches)<512,'too many hitch contexts')
  row=self.hitches.setdefault(group,dict(camera=camera,native=native,content=content,reports=0,largest_stage_counts={},worst_ms=0))
  row['reports']+=1
  counts=row['largest_stage_counts']
  counts[key]=counts.get(key,0)+1
  if total>row['worst_ms']:
   row.update(worst_ms=total,worst_stages_ms=dict(zip(HITCH,values)))
 def eye(self,body):
  if body.endswith('; native presentation retained') and 'frame=' not in body:return
  m=eye_record.fullmatch(body)
  require(m,'malformed coverage record')
  frame,eye,w,h,*counts=map(int,m.groups())
  require(0<w<=16384 and 0<h<=16384 and sum(counts)==w*h,'invalid coverage total')
  if eye==0:
   require(self.left is None and (self.last is None or frame>self.last),'duplicate or unordered stereo frame')
   require(frame<2**64,'frame overflow')
   self.left=(frame,w,h,counts)
   return
  require(self.left is not None and self.left[0]==frame,'mismatched stereo pair')
  _,lw,lh,left=self.left
  self.left=None
  self.last=frame
  joint=self.coincidence
  joint['coverage_pairs']+=1
  v=self.vehicles
  if v.version=='vehicle154' and v.last==frame and v.packet_pair is not None:
   x,y=v.packet_pair
   joint['matched_frames']+=1
   joint['both_scheduled' if x and y else 'one_eye_scheduled' if x or y else 'neither_scheduled']+=1
   pct=[100*left[0]/(lw*lh),100*counts[0]/(w*h)]
   gap=round(abs(pct[0]-pct[1]),5)
   if joint['worst_gap'] is None or gap>joint['worst_gap']['gap_pp']:
    joint['worst_gap']=dict(frame=frame,gap_pp=gap,scheduled=[x,y],whole_eye_consistency_pct=[round(t,5) for t in pct])
  key=(lw,lh,w,h)
  require(key in self.coverage or len(self.coverage)<256,'too many resolution changes')
  row=self.coverage.setdefault(key,dict(eye0_size=[lw,lh],eye1_size=[w,h],pairs=0,eyes=[dict.fromkeys(BINS,0) for i in range(2)],max_consistency_difference_pp=0))
  row['pairs']+=1
  for target,data in zip(row['eyes'],[left,counts]):
   for k,v in zip(BINS,data):target[k]+=v
  slices=row.setdefault('pair_summary',dict(one_eye_zero=0,both_zero=0,reset_pixels_present=0,largest_gap={},lowest_coverage={}))
  slices['one_eye_zero']+=int(bool(left[0])!=bool(counts[0]))
  slices['both_zero']+=int(not (left[0] or counts[0]))
  slices['reset_pixels_present']+=int(bool(left[1] or counts[1]))
  pct=[100*left[0]/(lw*lh),100*counts[0]/(w*h)]
  diff=abs(pct[0]-pct[1])
  for k,v in [('largest_gap',diff),('lowest_coverage',-min(pct))]:
   if not slices[k] or v>slices[k]['score']:
    slices[k]=dict(score=v,frame=frame,consistent_pct=[round(x,5) for x in pct],pixels=[dict(zip(BINS,x)) for x in (left,counts)])
  row['max_consistency_difference_pp']=max(row['max_consistency_difference_pp'],round(diff,5))
 def pool_record(self,body):
  fields='frame created reused cut_transfers denied evicted'.split()
  match=re.fullmatch(' '.join(k+r'=([0-9]{1,20})' for k in fields),body)
  require(match,'invalid pool counters')
  sample=dict(zip(fields,map(int,match.groups())))
  require(max(sample.values())<2**64,'pool counter overflow')
  pool=self.pool
  previous=pool.get('latest')
  pool['samples']+=1
  if previous:
   require(previous['frame']<sample['frame'],'unordered pool record')
   if any(sample[k]<previous[k] for k in fields[1:]):pool['counter_breaks']+=1
   else:
    pool['observed_intervals']+=1
    for k in fields[1:]:
     change=sample[k]-previous[k]
     pool['delta'][k]+=change
     if k=='denied' and change>pool['max_denied_delta']:
      pool.update(max_denied_delta=change,denied_interval=[previous['frame'],sample['frame']])
  pool['latest']=sample
 def observe(self,line):
  tag=re.search(r'\[b3xr-(recovery139|streak140|upscale|hitch|temporal80|temporal|depth|motion-lab|vehicle83|vehicle154|material98|early97|pair98|cost104|pool105|pair99)\]',line)
  if not tag:return
  require(line.count('[b3xr-')==1,'mixed telemetry line')
  body=line[tag.end():].strip()
  name=tag[1]
  if name=='upscale':return self.upscale(body)
  if name=='hitch':return self.hitch(body)
  if name=='temporal':
   if body.startswith('shadow pair'):
    m=re.fullmatch(r'shadow pair committed=([01]) valid=([01]) reset_bits=([0-9]{1,10}); both eyes only, no DLSS evaluation or active jitter',body)
    require(m and int(m[1])<=int(m[2]),'invalid history state')
    k=tuple(map(int,m.groups()))
    require(k in self.matrix or len(self.matrix)<512,'too many history states')
    self.matrix[k]=self.matrix.get(k,0)+1
   return
  self.lab=True
  if name in ('vehicle83','vehicle154'):self.vehicles.observe(name,body)
  if name in self.timing.fields:self.timing.observe(name,body)
  if name in self.colour.formats:self.colour.observe(name,body)
  if name in ('recovery139','streak140'):self.recovery.observe(name,body)
  if name=='pool105':self.pool_record(body)
  if name=='temporal80':self.eye(body)
  if name=='depth' and 'fence_complete=' in body:
   m=re.search(r'fence_complete=([01]);',body)
   require(m,'invalid depth receipt')
   state=int(m[1])
   if self.depth_states and self.depth_states[-1]!=state:self.transitions+=1
   self.depth_states=[state]
 def finish(self):
  require(self.left is None,'incomplete stereo pair')
  for group in self.coverage.values():
   for eye in group['eyes']:eye['consistent_pct']=round(100*eye['consistent']/sum(eye.values()),5)
   for k in ('largest_gap','lowest_coverage'):group['pair_summary'][k].pop('score',None)
  return dict(same_frame_diagnostics=self.coincidence,vehicle_motion=self.vehicles.finish(),lab_cpu=self.timing.finish(),colour_patches=self.colour.finish(),history_recovery=self.recovery.finish(),pool_samples=self.pool if self.pool['samples'] else None,upscaling=dict(state_reports=self.upscale_count,reason_counts=self.reasons,
    stereo_fallback_reports=self.fallbacks,allocation_errors=self.alloc_errors,requested_modes=sorted(self.modes),
    latest=self.latest,last_stereo=self.last_stereo),hitches=list(self.hitches.values()),suppressed_unattributed=self.suppressed,
    lab_markers=self.lab,coverage=list(self.coverage.values()),last_depth_receipt=self.depth_states[0] if self.depth_states else None,
    depth_state_changes=self.transitions,history_status_records=[dict(committed=c,valid=v,reset_bits=r,records=n) for (c,v,r),n in self.matrix.items()])
def read_lines(stream):
 total=0
 while True:
  raw=stream.readline(65536)
  if not raw:return
  total+=len(raw)
  require(total<=128*1024**2 and len(raw)<65536,'log exceeds read limits')
  require(raw.endswith(b'\n'),'incomplete final line')
  yield raw.decode('ascii','replace')

def exclusion(ctx):
 if ctx['content'] not in ('2','3'):return 'non_stereo'
 if ctx['capture_depth']!='0' or ctx['depth_view']!='0':return 'depth_diagnostics'
 if ctx['focused']!='1':return 'unfocused'
 for k in ('paused','editing','cinematic','crashed'):
  if ctx[k]!='0':return k
 return None

def summarize(stream):
 # CPU windows are independent of history windows. Never infer matching frames.
 names='n valid continuous seed failed gap cut resources invalid'.split()
 hist=dict.fromkeys(names,0)
 groups={}
 active=None
 audit=None
 extra=Evidence()
 for line in checked_records(read_lines(stream)):
  extra.observe(line)
  indicator=re.search(r'\[b3xr-temporal\] shadow CPU matrix audit enabled=([01]) ',line)
  if indicator:
   require(audit is None or audit==int(indicator[1]),'inconsistent audit modes')
   audit=int(indicator[1])
  found=re.search(r'\[b3xr-(cpu|split111|rear110|rear150|history115|command-reuse)\]',line)
  if not found:continue
  require(len(re.findall(r'\[b3xr-',line))==1,'mixed records')
  tag=found[1]
  body=line[found.end():].strip()
  if tag=='history115':
   for name,value in zip(names,re.findall(r'=([0-9]+)',body)):hist[name]+=int(value)
   continue
  if tag=='cpu':
   keys,_,data=body.partition('; CPU wall ms mean/p95: ')
   ctx=dict(x.split('=') for x in keys.split())
   require(ctx['adaptive'] in ('0','1') and data.endswith('; NOT GPU timestamps; camera/native/scene windows separated'),'unknown timing format')
   require(ctx['content'] in ('0','1','2','3'),'unknown scene presentation')
   for name in ('mirror','capture_depth','focused','paused','editing','cinematic','crashed'):
    require(ctx[name] in ('0','1'),'bad scene flag')
   key=tuple(ctx.values())
   if key not in groups:
    require(len(groups)<512,'too many distinct contexts')
    groups[key]=dict(context=ctx,windows=0,mean_ms={},max_window_p95_ms={},rear_fresh=0,rear_reused=0,command_calls=[0]*3,command_skips=[0]*3)
   active=groups[key]
   active['windows']+=1
   window_means={}
   for stage,a,b in re.findall(r'(\w+) ('+number+')/('+number+')',data):
    means=active['mean_ms']
    means[stage]=means.get(stage,0)+float(a)
    window_means[stage]=float(a)
    peaks=active['max_window_p95_ms']
    peaks[stage]=max(peaks.get(stage,0),float(b))
   reasons=None
   split_seen=False
   commands=False
  elif tag=='command-reuse':
   require(active is not None and not commands,'unpaired command counters')
   m=re.fullmatch(r'enabled=([01]) frames=240 calls vertex/fragment/samplers='+r'/'.join([r'([0-9]{1,20})']*3)+r' skipped='+r'/'.join([r'([0-9]{1,20})']*3)+r'; exact bytes/bindings; reset at pass/pipeline/command boundary',body)
   require(m,'invalid command counters')
   enabled,*values=map(int,m.groups())
   require(all(v<2**64 for v in values),'command counter overflow')
   require(all(x<=y for x,y in zip(values[3:],values[:3])),'command skips exceed calls')
   require(enabled or not any(values[3:]),'disabled command reuse reports skips')
   require(active.setdefault('reuse_enabled',enabled)==enabled,'reuse changed within context')
   for j,value in enumerate(values):
    active['command_calls' if j<3 else 'command_skips'][j%3]+=value
   commands=True
  elif tag=='split111':
   require(commands,'missing command counters')
   for stage,value in zip(split,re.findall(r'=('+number+')',body)):
    means=active['mean_ms']
    means[stage]=means.get(stage,0)+float(value)
    window_means[stage]=float(value)
   # Combined time is printed to 3 decimals and components to 6 decimals.
   combined=window_means['submit_fence_wait']
   parts=sum(window_means[k] for k in split[:3])
   require(abs(combined-parts)<=.000501501,'submit timing split mismatch')
   wait=window_means['fence_wait']
   active['max_window_mean_wait_ms']=max(active.get('max_window_mean_wait_ms',0),wait)
   active['wait_majority_windows']=active.get('wait_majority_windows',0)+int(wait>parts*.5)
   eyes=window_means['eye0_encode']+window_means['eye1_encode']
   active['wait_above_both_eyes_windows']=active.get('wait_above_both_eyes_windows',0)+int(wait>eyes)
   split_seen=True
   if ctx['rear']=='0':active=None
  elif tag=='rear150':
   require(active is not None and split_seen and reasons is None and ctx['rear']=='1' and ctx['adaptive']=='1','unexpected refresh reasons')
   fields='ineligible discontinuity unseeded nonmonotonic expired cheap'.split()
   counts=re.fullmatch(' '.join(k+r'=([0-9]{1,3})' for k in fields),body)
   require(counts,'bad refresh reasons')
   reasons=dict(zip(fields,map(int,counts.groups())))
  else:
   fresh,reused,adaptive=map(int,re.findall(r'=([0-9]+)',body.partition(' pressure177=')[0]))
   require(adaptive or not reused,'disabled rear reuse reports hits')
   require(fresh+reused==240 and str(adaptive)==ctx['adaptive'],'rear count mismatch')
   if reasons is not None:
    require(sum(reasons.values())==fresh,'refresh reasons disagree')
    totals=active.setdefault('refresh_reasons',dict.fromkeys(reasons,0))
    for k,v in reasons.items():totals[k]+=v
    active['reason_windows']=active.get('reason_windows',0)+1
   active['rear_fresh']+=fresh
   active['rear_reused']+=reused
   active['reuse_hit_windows']=active.get('reuse_hit_windows',0)+int(reused>0)
   active['over_half_reused_windows']=active.get('over_half_reused_windows',0)+int(reused>120)
   active=None
 exclusions={}
 race=0
 for g in groups.values():
  why=exclusion(g['context'])
  if why:exclusions[why]=exclusions.get(why,0)+g['windows']
  else:race+=g['windows']
  g['mean_ms']={k:round(v/g['windows'],6) for k,v in g['mean_ms'].items()}
 return dict(check='P156',evidence=extra.finish(),audit_enabled=audit,stereo_windows=race,excluded=exclusions,cpu_windows=sum(g['windows'] for g in groups.values()),contexts=list(groups.values()),
             history_cpu_only=hist if hist['n'] else None,command_order=['vertex','fragment','samplers'],
             gpu_timings_available=False,dlss_evaluated=False,exit_status='unknown')

class MeteredLog:
 def __init__(self,stream):
  self.stream=stream
  self.digest=hashlib.sha256()
 def readline(self,n):
  line=self.stream.readline(n)
  self.digest.update(line)
  return line

def distinct_sessions(inputs):
 seen=set()
 return [session(item,seen) for item in inputs]

def session(folder,seen=None):
 path=folder/'logs/native.log'
 for component in (folder,path.parent,path):
  require(not component.is_symlink(),'linked session entry')
 before=path.stat()
 require(stat.S_ISREG(before.st_mode) and before.st_size<=128*1024**2,'unsupported log')
 with path.open('rb') as stream:
  reader=MeteredLog(stream)
  result=summarize(reader)
  after=os.fstat(stream.fileno())
 for end in (after,path.stat()):
  require(os.path.samestat(before,end) and before.st_size==end.st_size and before.st_mtime_ns==end.st_mtime_ns,'log changed during read')
 if seen is not None:
  fingerprint=reader.digest.digest()
  require(fingerprint not in seen,'Repeated log contents. Provide three independent runs.')
  seen.add(fingerprint)
 result['requested_selection']=selection(folder)
 return result

def compare(results,experiment):
 require(experiment in ('adaptive','reuse-off','renderer'),'unknown experiment')
 require(len(results)==3,'need baseline, experiment and repeat')
 picks=[r.get('requested_selection') for r in results]
 if experiment=='renderer':
  require(picks==[dict(renderer=r,mode='normal') for r in ('baseline','p147','baseline')],'Need normal baseline, P147, baseline selections')
 elif any(picks):
  require(all(picks) and len({x['renderer'] for x in picks})==1,'Mixed or missing renderer selections')
  require([x['mode'] for x in picks]==['normal',experiment,'normal'],'Mode selection mismatch')
 up=[r['evidence']['upscaling'] for r in results]
 require(not any(g['stereo_fallback_reports'] or g['allocation_errors'] for g in up),'upscale fallback in comparison')
 require(len(up[0]['requested_modes'])<=1,'multiple requested quality modes')
 require(all(g['requested_modes']==up[0]['requested_modes'] for g in up),'inconsistent requested quality evidence')
 maps=[]
 for i,result in enumerate(results):
  require(result['audit_enabled']==0 and result['history_cpu_only'] is None,'comparison requires confirmed audit-off logs')
  require(not result['evidence']['lab_markers'] and not result['evidence']['history_status_records'],'diagnostic markers in comparison')
  table={}
  for g in result['contexts']:
   c=g['context'].copy()
   require(c['capture_depth']=='0' and c['depth_view']=='0','depth diagnostics in comparison')
   if c['content'] in ('2','3') and up[0]['requested_modes']:
    require(int(c['upscale'])==up[0]['requested_modes'][0],'reported quality and measured window disagree')
   adaptive=int(c.pop('adaptive'))
   require(adaptive==int(i==1 and experiment=='adaptive') and
           g['reuse_enabled']==int(i!=1 or experiment!='reuse-off'),'unexpected experiment flags')
   if exclusion(c):continue
   if experiment=='adaptive' and c['rear']!='1':continue
   if g['windows']<2:continue
   table[tuple(sorted(c.items()))]=g
  maps.append(table)
 rows=[]
 withheld=[]
 for key in sorted(set(maps[0]).intersection(*maps[1:])):
  a,b,d=[m[key] for m in maps]
  reason=None
  if experiment=='adaptive':
   if not b['rear_reused']:reason='no-rear-reuse-observed'
   elif b.get('over_half_reused_windows'):reason='check-sampling-or-reuse-cadence'
  if experiment=='reuse-off' and not (sum(a['command_skips']) and sum(d['command_skips'])):
   reason='no-command-skips-in-one-or-both-controls'
  if reason:
   withheld.append(dict(context=dict(key),reason=reason,trial_windows=b['windows'],trial_reused=b['rear_reused'],reason_windows=b.get('reason_windows',0),refresh_reasons=b.get('refresh_reasons')))
   continue
  def delta(k):
   x,y,z=[g['mean_ms'][k] for g in (a,b,d)]
   return dict(change_ms=round(y-(x+z)/2,6),baseline_spread_ms=round(abs(z-x),6))
  def breakdown(g):
   renders=g['rear_fresh']+g['rear_reused']
   return dict(refresh_reasons=g.get('refresh_reasons'),reason_windows=g.get('reason_windows',0),wait_majority_windows=g['wait_majority_windows'],
      wait_above_both_eyes_windows=g['wait_above_both_eyes_windows'],
      max_window_mean_wait_ms=g['max_window_mean_wait_ms'],
      max_window_p95_ms=g['max_window_p95_ms'].copy(),
      reuse_hit_windows=g.get('reuse_hit_windows',0),rear_updates=renders,rear_fresh=g['rear_fresh'],rear_reused=g['rear_reused'],
      rear_reuse_pct=round(100*g['rear_reused']/renders,3) if renders else None,
      cpu_mean_ms={k:g['mean_ms'][k] for k in ('rear_encode','mirror_encode','submit_associate','fence_wait','retire','xr_end')})
  rows.append(dict(runs=[breakdown(g) for g in (a,b,d)],context=dict(key),windows=[g['windows'] for g in (a,b,d)],
                   stages={k:delta(k) for k in stages+split}))
 for row in rows:
  row['outside_baseline_spread']={k:('lower' if v['change_ms']<0 else 'higher')
      for k,v in row['stages'].items() if abs(v['change_ms'])>v['baseline_spread_ms']}
 return dict(experiment=experiment,requested_modes=up[0]['requested_modes'],matched=rows,gpu_timings_available=False,
    withheld=withheld,qualifying_contexts=[len(m) for m in maps],common_contexts=len(set(maps[0]).intersection(*maps[1:])))

def options(argv):
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 ap.add_argument('--iso',type=Path)
 ap.add_argument('--renderer',choices=['baseline'],default='baseline')
 group=ap.add_mutually_exclusive_group()
 group.add_argument('--report',action='store_true',help='Read-only JSON summary on stdout')
 group.add_argument('--play',action='store_true',help='Explicitly start one fresh session after preflight')
 group.add_argument('--compare',nargs=4,metavar=('EXPERIMENT','BASE','TRIAL','REPEAT'),help='Closed sessions only, adaptive, reuse-off or renderer')
 group.add_argument('--session',type=Path,help='Read a closed private session folder offline')
 ap.add_argument('--mode',choices=['normal','history','adaptive','reuse-off'],help='Explicit play only. Default is normal')
 opt=ap.parse_args(argv)
 if opt.renderer!='baseline' and (opt.session or opt.compare):ap.error('renderer is read from the session')
 if opt.mode and not opt.play:ap.error('--mode requires --play')
 if opt.compare:
  if opt.iso or opt.compare[0] not in ('adaptive','reuse-off','renderer'):ap.error('invalid comparison')
 if opt.session and opt.iso:ap.error('--session cannot use --iso')
 return opt
def restrictions(env,uid,flatpak):
 issues=[]
 if env.get('FLATPAK_ID') or flatpak:issues.append('Sandbox profile redirection not qualified')
 if uid==0:issues.append('Use an ordinary user account')
 return issues

def capacity151(root):
 # Filesystem space is available to the caller. MemAvailable is system-wide.
 free=nodes=ram=None
 try:
  fs=os.statvfs(root)
  free=max(0,fs.f_bavail)*fs.f_frsize if fs.f_frsize>0 else None
  nodes=max(0,fs.f_favail) if fs.f_files>0 else None
 except (AttributeError,OSError):
  try:free=shutil.disk_usage(root).free
  except OSError:pass
 if sys.platform=='linux':
  try:
   with open('/proc/meminfo','rb') as f:
    found=re.search(rb'^MemAvailable:[ \t]+([0-9]{1,16})[ \t]+kB[ \t]*$',f.read(65536),re.M)
    if found:ram=int(found[1])*1024
  except OSError:pass
 return dict(package_free_bytes=free,available_inodes=nodes,system_mem_available_bytes=ram)

def capacity_report151(root):
 data=capacity151(root)
 print('Session resources',json.dumps(data,sort_keys=True))
 require(data['package_free_bytes']!=0 and data['available_inodes']!=0,'Package filesystem has no free space or file entries')
 if None in data.values():print('Some resource readings unavailable. Confirm capacity before play.')
 print('Resource snapshot only. Runtime memory and cache growth have not been qualified.')

def registry160(home,config=None):
 # Use the account registry even if Steam passes a per-title XDG directory.
 source=home/'.config/openvr/openvrpaths.vrpath'
 require(source.is_file() and source.stat().st_size<=65536,'Frame SteamVR registry missing or too large')
 with source.open('rb') as f:raw=f.read(65537)
 require(len(raw)<=65536,'Frame SteamVR registry changed')
 try:doc=json.loads(raw)
 except (ValueError,UnicodeError):raise ValueError('Malformed Frame SteamVR registry') from None
 require(isinstance(doc,dict) and doc.get('jsonid')=='vrpathreg' and doc.get('version')==1,'Invalid Frame SteamVR registry')
 for key in ('runtime','config','log'):
  paths=doc.get(key)
  require(isinstance(paths,list) and paths and isinstance(paths[0],str) and Path(paths[0]).is_absolute() and Path(paths[0]).is_dir(),'Missing SteamVR '+key+' directory')
 require(os.access(doc['log'][0],os.W_OK),'SteamVR log directory unavailable')
 if config is not None:
  dest=config/'openvr'
  dest.mkdir(mode=0o700)
  snap=dest/source.name
  with snap.open('xb') as out:out.write(raw)
  require(snap.read_bytes()==raw,'SteamVR registry copy failed')
 return raw

def profile161(root):
 base=root/'userdata'
 if not base.exists():
  temp=Path(tempfile.mkdtemp(prefix='seed-',dir=root))
  (temp/'vr').mkdir()
  (temp/'native/saves').mkdir(parents=True)
  for name in ('camera-settings.json','spatial-hud-settings.json','vr-settings.ini'):
   shutil.copyfile(root/'defaults'/name,temp/'vr'/name)
  ini=temp/'vr/vr-settings.ini'
  text=ini.read_text()
  for key,val in dict(upscale=1).items():
   text,count=re.subn('(?m)^'+key+r' [0-9]+$',key+' '+str(val),text)
   require(count==1,'Missing or ambiguous tuning field '+key)
  ini.write_text(text)
  temp.rename(base)
 for p in [base,base/'vr',base/'native',base/'native/saves']:
  require(p.is_dir() and p.resolve()==p,'Profile directory redirected')
  for item in p.iterdir():
   require(not item.is_symlink() and (item.is_dir() or (item.is_file() and item.stat().st_nlink==1)),'Linked profile entry')
 return base
def launch161(root,args,env):
 base=profile161(root)
 vr=base/'vr'
 c=json.loads((vr/'camera-settings.json').read_text())
 h=json.loads((vr/'spatial-hud-settings.json').read_text())
 require(c['mode'] in ('native','hood','driver'),'Bad camera mode')
 def yn(v):
  require(type(v)==bool,'Invalid visibility')
  return 'on' if v else 'off'
 def pos(name):
  a=[c[name+'_'+x] for x in ['right','height','forward']]
  require(all(type(v) in (int,float) and -10<=v<=10 for v in a),'Invalid seat')
  return ','.join(map(str,a))
 args[args.index('--render-args')+1]='--openxr --xr-spatial-hud --xr-hud '+yn(h['hud_visible'])+' --xr-camera '+c['mode']+' --xr-hood-offset '+pos('hood')+' --xr-driver-offset '+pos('driver')+' --xr-car-visible '+yn(c['show_car'])+' --xr-horizon-lock '+yn(c['horizon_lock'])+' --msaa 1'
 args[args.index('--saves')+1]=str(base/'native/saves')
 env.update(B3PORT_USER_DIR=str(base/'native'),B3NATIVE_SAVES_ROOT=str(base/'native/saves'),B3_FRAME_PREVIEW_ROOT=str(base),B3_XR_HUD_LAYOUTS=str(vr/'hud-layouts.txt'),B3_MSAA='1',B3_XR_COMMAND_REUSE='1',B3_XR_REAR_ADAPTIVE='1')
 print('[P210] private persistent profile, camera',c['mode'],'MSAA=1 reuse=fragment+bindings mirror=guarded gaze=xy-fsr wide=1 easu=fast edge=fast grid=adaptive eye-cull=1 rear-cull=1 blend-trial=1 material-probe=1 mv-depth=1 mirror=guarded',flush=True)

def preflight(opt,stages=None):
 if stages is None:stages={}
 stages['package']='checking'
 m=verify(ROOT)
 print('Package hashes and ARM64 headers passed.')
 stages.update(package='passed',platform='checking')
 missing=check_platform(ROOT,m,os.environ)
 stages.update(platform='unresolved' if missing else 'passed',resources='checking')
 capacity_report151(ROOT)
 stages.update(resources="checked",renderer="checking")
 if opt.renderer=='p147':
  trial(ROOT,os.sysconf('SC_PAGE_SIZE'))
  print('P147 file and dependency check passed')
 stages.update(renderer='passed',session='checking')
 if missing:print('Library issues:',', '.join(missing))
 stages['registry']='checking'
 registry160(Path.home())
 stages['registry']='passed'
 print('SteamVR registry and runtime, configuration and log directories verified.')
 issues=restrictions(os.environ,getattr(os,'geteuid',lambda:None)(),Path('/.flatpak-info').exists())
 for issue in issues:print(issue)
 display=bool(os.environ.get('DISPLAY','').strip())
 stages.update(session='restricted' if issues else 'passed',display='declared' if display else 'missing',disc='checking' if opt.iso else 'skipped')
 if not display:print('No X11 DISPLAY. This build requires X11 or XWayland.')
 if opt.iso:
  require(opt.iso.is_file(),'Owned ISO must be a regular file')
  iso=opt.iso.resolve(strict=True)
  with iso.open('rb') as stream:
   before=os.fstat(stream.fileno())
   disc(stream)
   after=os.fstat(stream.fileno())
  for item in (after,iso.stat()):
   require(os.path.samestat(before,item) and before.st_size==item.st_size and before.st_mtime_ns==item.st_mtime_ns,'Disc image changed during verification')
  stages['disc']='passed'
  print('USA executable fingerprint passed.')
 if not opt.iso:print('No disc supplied. Disc check skipped.')
 stages['directory']='checking'
 if not os.access(ROOT,os.W_OK|os.X_OK):raise ValueError('Use a writable package directory')
 if not opt.play:
  stages['directory']='passed'
  print('Preflight complete. Runtime, device and graphics availability remain untested.')
  if missing or issues or not display:sys.exit(2)
  return
 require(not missing,'Library locations unresolved. Review the missing files before play.')
 require(not issues,'Session restrictions unresolved')
 require(opt.iso and display,'Play requires --iso and a working X11 display')
 os.umask(0o077)
 state=Path(tempfile.mkdtemp(prefix='private-',dir=str(ROOT)))
 print('New isolated session',state.name,flush=True)
 for n in ('native/saves','vr','logs','mods','cache/hd','cache/warm','config','data','tmp','state','cache/mesa','cache/gl'):
  (state/n).mkdir(parents=True,exist_ok=True)
 for name in ('camera-settings.json','spatial-hud-settings.json','vr-settings.ini'):
  shutil.copyfile(ROOT/'defaults'/name,state/'vr'/name)
 args,env=configuration(ROOT,state,iso,os.environ,m['files']['data/driver-profiles.txt'],opt.renderer)
 record(state,opt.renderer,opt.mode or 'normal')
 diagnostics(env,opt.mode or 'normal')
 registry160(Path.home(),Path(env['XDG_CONFIG_HOME']))
 print('[b3xr-runtime] P210 private SteamVR registry staged',flush=True)
 launch161(ROOT,args,env)
 os.chdir(state)
 # Direct handoff. No observer, watchdog, session deadline or automatic cleanup.
 pid=os.fork()
 if not pid:
  try:os.execve(args[0],args,env)
  except OSError:os._exit(127)
 while True:
  try:
   status=os.waitpid(pid,0)[1]
   break
  except KeyboardInterrupt:
   print('[P210] interrupted while waiting for native exit',flush=True)
 rc=os.waitstatus_to_exitcode(status)
 print('[P210] native exit',rc,'signal' if rc<0 else 'status',flush=True)
 sys.exit(rc if rc>=0 else 128-rc)
def report(opt):
 require(not opt.play,'A report cannot start a session')
 capture=io.StringIO()
 code=0
 failure=None
 try:
  stages=dict.fromkeys("package platform resources renderer session display disc directory".split(),"not_checked")
  with contextlib.redirect_stdout(capture):preflight(opt,stages)
 except SystemExit as e:code=e.code
 except (OSError,ValueError,KeyError,TypeError,struct.error) as e:
  code=1
  failure=str(e) if type(e)==ValueError else type(e).__name__
 for k,state in stages.items():
  if state=='checking':stages[k]='failed'
 blockers=[k for k,v in stages.items() if v in ('failed','restricted','missing','unresolved')]
 return code,dict(stages=stages,blockers=blockers,disc_validated=stages['disc']=='passed',check='P156',package='P210',renderer_build='P210',requested_renderer=opt.renderer,disc_requested=opt.iso is not None,exit_code=code,
                  checks=capture.getvalue().splitlines(),failure=failure,game_started=False,device_tested=False)
def main():
 opt=options(sys.argv[1:])
 if opt.compare:
  folders=list(map(Path,opt.compare[1:]))
  files=[(d/'logs/native.log').stat() for d in folders]
  require(len({(st.st_dev,st.st_ino) for st in files})==3,'three distinct log files required')
  result=compare(distinct_sessions(folders),opt.compare[0])
  print(json.dumps(result,indent=2))
  sys.exit(0 if result['matched'] else 2)
 if opt.session:
  result=session(opt.session)
  print(json.dumps(result,indent=2))
  sys.exit(0 if result['cpu_windows'] else 2)
 if opt.report:
  code,data=report(opt)
  print(json.dumps(data,indent=2))
  sys.exit(code)
 preflight(opt)
if __name__=='__main__':
 try:main()
 except (OSError,ValueError,KeyError,TypeError,struct.error) as exc:
  detail=str(exc) if type(exc)==ValueError else type(exc).__name__
  print('Check or startup failed:',detail,file=sys.stderr)
  sys.exit(1)
