#!/bin/bash
# Rebuilds the offline HTML, the desktop app, the release zips and the update files from ../index.html
# VERSION = app version, update-base.txt = public base URL of the update folder (empty = no updater), NOTES.txt = release notes
set -e
cd "$(dirname "$0")"
python3 - <<'PY'
import json,os
ver=open('VERSION').read().strip();base=open('update-base.txt').read().strip().rstrip('/')
src=open('../index.html').read().replace('<link rel="artifact-thumbnail" href="thumb.jpg">\n','')
fonts=open('fonts-inline.css').read()
link='<link href="https://fonts.googleapis.com/css2?family=Black+Ops+One&family=Rubik:wght@400;600;800&display=swap" rel="stylesheet">'
assert link in src
src=src.replace('<link rel="preconnect" href="https://fonts.googleapis.com">\n','').replace(link,'<style>\n'+fonts+'\n</style>').replace('__APPVER__',ver)
open('plastikfront.html','w').write(src.replace('__UPDATE_URL__',''))
app=src.replace('__UPDATE_URL__',base+'/manifest.json' if base else '').replace('<title>Plastikfront</title>','<title>Plastikfront</title>\n<script src="/js/neutralino.js"></script>',1)
open('plastikfront-app/resources/index.html','w').write(app)
c=json.load(open('plastikfront-app/neutralino.config.json'));c['version']=ver;json.dump(c,open('plastikfront-app/neutralino.config.json','w'),indent=2,ensure_ascii=False)
PY
(cd plastikfront-app && rm -rf dist && neu build --release >/dev/null)
A=plastikfront-app/dist/Plastikfront; R=../release
rm -rf $R && mkdir -p $R/update && cp LIESMICH.txt $R/ && cp plastikfront.html $R/Plastikfront-Browser.html
mkdir -p /tmp/pfw/Plastikfront /tmp/pfa/Plastikfront
cp $A/Plastikfront-win_x64.exe $A/resources.neu LIESMICH.txt /tmp/pfw/Plastikfront/
cp $A/* LIESMICH.txt plastikfront.html /tmp/pfa/Plastikfront/ && mv /tmp/pfa/Plastikfront/plastikfront.html /tmp/pfa/Plastikfront/Plastikfront-Browser.html
(cd /tmp/pfw && zip -qr - Plastikfront) > $R/Plastikfront-Windows.zip
(cd /tmp/pfa && zip -qr - Plastikfront) > $R/Plastikfront-Alle-Systeme.zip
rm -rf /tmp/pfw /tmp/pfa
cp $A/resources.neu $R/update/resources.neu
python3 - <<'PY'
import json
ver=open('VERSION').read().strip();base=open('update-base.txt').read().strip().rstrip('/')
notes=[l.strip() for l in open('NOTES.txt') if l.strip()]
json.dump({"applicationId":"app.plastikfront.game","version":ver,"resourcesURL":base+"/resources.neu","data":{"notes":notes}},open('../release/update/manifest.json','w'),indent=2,ensure_ascii=False)
PY
ls -la $R $R/update
