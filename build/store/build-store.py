#!/usr/bin/env python3
"""Builds the Microsoft Store package (MSIX, unsigned: the Store signs it).
Run ../rebuild.sh first. Differences to the normal app: no built-in updater, data in the user folder instead of the program folder.
usage: build-store.py [output folder]"""
import base64,hashlib,json,os,shutil,subprocess,sys,zipfile
from xml.sax.saxutils import escape,quoteattr
H=os.path.dirname(os.path.abspath(__file__));B=os.path.dirname(H);APP=os.path.join(B,'plastikfront-app')
out=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'out'));W=os.path.join(out,'_work');shutil.rmtree(W,ignore_errors=True);os.makedirs(W)
real=os.path.exists(os.path.join(H,'store.json'));C=json.load(open(os.path.join(H,'store.json' if real else 'store.example.json')))
ver=open(os.path.join(B,'VERSION')).read().strip();V='.'.join((ver.split('.')+['0','0'])[:3])+'.0'   # the 4th number belongs to the Store
# --- app without updater
P=os.path.join(W,'app');shutil.copytree(APP,P,ignore=shutil.ignore_patterns('dist'))
f=os.path.join(P,'resources/index.html');s=open(f).read();base=open(os.path.join(B,'update-base.txt')).read().strip().rstrip('/')+'/manifest.json'
assert s.count("UPDATE_URL='"+base+"'")==1;s=s.replace("UPDATE_URL='"+base+"'","UPDATE_URL=''");open(f,'w').write(s)
f=os.path.join(P,'neutralino.config.json');c=json.load(open(f));c['dataLocation']='system';c['storageLocation']='system'
c['nativeAllowList']=[x for x in c['nativeAllowList'] if not x.startswith('updater')];json.dump(c,open(f,'w'),indent=2,ensure_ascii=False)
subprocess.run(['neu','build','--release'],cwd=P,check=True,stdout=subprocess.DEVNULL)
D=os.path.join(P,'dist/Plastikfront');R=os.path.join(W,'pkg');os.makedirs(R+'/Assets')
shutil.copy(D+'/Plastikfront-win_x64.exe',R);shutil.copy(D+'/resources.neu',R);shutil.copy(os.path.join(H,'LIZENZEN.txt'),R)
# --- tiles
from PIL import Image
ic=Image.open(os.path.join(APP,'resources/icons/appIcon.png')).convert('RGBA')
for n,w,h,k in[('StoreLogo',50,50,1),('Square44x44Logo',44,44,1),('Square71x71Logo',71,71,.8),('Square150x150Logo',150,150,.66),('Square310x310Logo',310,310,.66),('Wide310x150Logo',310,150,.8),('SplashScreen',620,300,.7)]:
    z=int(min(w,h)*k);im=Image.new('RGBA',(w,h),(0,0,0,0));im.alpha_composite(ic.resize((z,z),Image.LANCZOS),((w-z)//2,(h-z)//2));im.save(f'{R}/Assets/{n}.png')
q=quoteattr
open(R+'/AppxManifest.xml','w',encoding='utf-8').write(f'''<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10" xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10" xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities" IgnorableNamespaces="uap rescap">
  <Identity Name={q(C["identityName"])} Publisher={q(C["publisher"])} Version="{V}" ProcessorArchitecture="x64"/>
  <Properties>
    <DisplayName>{escape(C["displayName"])}</DisplayName>
    <PublisherDisplayName>{escape(C["publisherDisplayName"])}</PublisherDisplayName>
    <Description>Tower Defense mit Spielzeugsoldaten</Description>
    <Logo>Assets\\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.26100.0"/>
  </Dependencies>
  <Resources>
    <Resource Language="de-DE"/>
  </Resources>
  <Applications>
    <Application Id="Plastikfront" Executable="Plastikfront-win_x64.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName={q(C["displayName"])} Description="Tower Defense mit Spielzeugsoldaten" BackgroundColor="#24341a" Square150x150Logo="Assets\\Square150x150Logo.png" Square44x44Logo="Assets\\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\\Wide310x150Logo.png" Square71x71Logo="Assets\\Square71x71Logo.png" Square310x310Logo="Assets\\Square310x310Logo.png"/>
        <uap:SplashScreen Image="Assets\\SplashScreen.png" BackgroundColor="#24341a"/>
      </uap:VisualElements>
    </Application>
  </Applications>
  <Capabilities>
    <rescap:Capability Name="runFullTrust"/>
  </Capabilities>
</Package>
''')
# --- block map: SHA-256 of every 64 KB, files are stored uncompressed
fs=sorted(os.path.relpath(os.path.join(d,x),R).replace(os.sep,'/') for d,_,xs in os.walk(R) for x in xs);fs.sort(key=lambda x:x=='AppxManifest.xml')
m=['<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<BlockMap xmlns="http://schemas.microsoft.com/appx/2010/blockmap" HashMethod="http://www.w3.org/2001/04/xmlenc#sha256">']
for n in fs:
    b=open(f'{R}/{n}','rb').read();m.append(f'<File Name={q(n.replace("/",chr(92)))} Size="{len(b)}" LfhSize="{30+len(n.encode())}">'+''.join('<Block Hash="'+base64.b64encode(hashlib.sha256(b[i:i+65536]).digest()).decode()+'"/>' for i in range(0,len(b),65536))+'</File>')
m.append('</BlockMap>')
ct='<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="exe" ContentType="application/x-msdownload"/><Default Extension="neu" ContentType="application/octet-stream"/><Default Extension="png" ContentType="image/png"/><Default Extension="txt" ContentType="text/plain"/><Default Extension="xml" ContentType="application/vnd.ms-appx.manifest+xml"/><Override PartName="/AppxBlockMap.xml" ContentType="application/vnd.ms-appx.blockmap+xml"/></Types>'
name=f'{out}/Plastikfront_{V}_x64{"" if real else "_TEST"}.msix'
with zipfile.ZipFile(name,'w',zipfile.ZIP_STORED) as z:
    for n in fs:z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),open(f'{R}/{n}','rb').read())
    z.writestr(zipfile.ZipInfo('AppxBlockMap.xml',(2026,1,1,0,0,0)),''.join(m));z.writestr(zipfile.ZipInfo('[Content_Types].xml',(2026,1,1,0,0,0)),ct)
shutil.rmtree(W);print(name,os.path.getsize(name)//1024,'KB','' if real else '(Platzhalter-Identitaet, nur zum Pruefen)')
