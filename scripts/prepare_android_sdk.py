import hashlib,zipfile,subprocess,os
from pathlib import Path
root=Path.cwd();cache=root/'.tool-cache'; sdk=cache/'android-sdk'
curl=str(Path(os.environ['SystemRoot'])/'System32/curl.exe')
packs=[('platform-36_r02.zip','2c1a80dd4d9f7d0e6dd336ec603d9b5c55a6f576','platforms/android-36','android.jar'),('build-tools_r36_windows.zip','f16ccffd34de8790dede813a6c7d8e2c11a27b50','build-tools/36.0.0','aapt2.exe'),('platform-tools_r37.0.4-win.zip','1f41bf0a29e264e62226a9800c7e5b7c0f2b39e8','platform-tools','adb.exe')]
for name,sha,dest,sentinel in packs:
 p=cache/name; out=sdk/dest
 if(out/sentinel).exists(): continue
 subprocess.run([curl,'-fLsS','--retry','2','--max-time','95','--output',str(p),'https://dl.google.com/android/repository/'+name],check=True)
 assert hashlib.sha1(p.read_bytes()).hexdigest()==sha,name
 with zipfile.ZipFile(p) as z:
  names=z.namelist(); folder=next(x.rsplit('/',1)[0] for x in names if x.endswith('/'+sentinel))+'/'
  for n in names:
   if not n.startswith(folder) or n.endswith('/'): continue
   f=(out/n[len(folder):]).resolve()
   assert f.is_relative_to(out.resolve())
   f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(z.read(n))
 assert (out/sentinel).exists()
 p.unlink();print('Installed verified',dest,flush=True)
