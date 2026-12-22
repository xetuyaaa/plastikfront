#!/usr/bin/env python3
"""Checks a package from build-store.py: XML, all files listed, every block hash, header sizes, images, version, no updater inside."""
import base64,hashlib,io,struct,sys,zipfile
import xml.etree.ElementTree as ET
from PIL import Image
f=sys.argv[1];z=zipfile.ZipFile(f);raw=open(f,'rb').read();assert z.testzip() is None
bm=ET.fromstring(z.read('AppxBlockMap.xml'));ns={'b':'http://schemas.microsoft.com/appx/2010/blockmap'};L={x.get('Name').replace('\\','/'):x for x in bm.findall('b:File',ns)}
names=[i.filename for i in z.infolist()];assert set(L)==set(names)-{'AppxBlockMap.xml','[Content_Types].xml'},'Dateiliste'
for i in z.infolist():
    n,e=struct.unpack('<HH',raw[i.header_offset+26:i.header_offset+30])
    if i.filename in L:
        x=L[i.filename];d=z.read(i);assert int(x.get('Size'))==len(d) and int(x.get('LfhSize'))==30+n+e,i.filename
        h=[b.get('Hash') for b in x.findall('b:Block',ns)];assert h==[base64.b64encode(hashlib.sha256(d[k:k+65536]).digest()).decode() for k in range(0,len(d),65536)],i.filename
m=ET.fromstring(z.read('AppxManifest.xml'));F='{http://schemas.microsoft.com/appx/manifest/foundation/windows10}';idt=m.find(F+'Identity');v=idt.get('Version').split('.');assert len(v)==4 and v[3]=='0' and int(v[0])>0
txt=z.read('AppxManifest.xml').decode();app=m.find(f'{F}Applications/{F}Application');assert app.get('Executable') in names
import re
for a in set(re.findall(r'Assets\\[\w.]+',txt)):
    im=Image.open(io.BytesIO(z.read(a.replace('\\','/'))));s=re.search(r'(\d+)x(\d+)Logo',a);assert not s or im.size==(int(s[1]),int(s[2])),a
ct=z.read('[Content_Types].xml').decode()
for n in names:assert n.startswith('[') or f'Extension="{n.rsplit(".",1)[1]}"' in ct,n
r=z.read('resources.neu');assert b"UPDATE_URL='';" in r and b'"updater.*"' not in r and r.count(b'"dataLocation": "system"')==1 and r.count(b'"storageLocation": "system"')==1
assert z.read('Plastikfront-win_x64.exe')[:2]==b'MZ'
print('ok:',len(names),'Dateien,',sum(len(list(x)) for x in L.values()),'Bloecke, Version',idt.get('Version'),'| Name',idt.get('Name'))
