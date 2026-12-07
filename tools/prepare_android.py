#!/usr/bin/env python3
"""Prepare Android scaffolding from Flutter and extract public Firebase app config."""
import json, pathlib, shutil, subprocess, os, sys
root=pathlib.Path(__file__).resolve().parents[1]
out=root/'build_android'
if out.exists(): shutil.rmtree(out)
subprocess.run(['flutter','create','--platforms=android','--org','com.damar','--project-name','cprconnect',str(out)],check=True)
shutil.copy2(root/'pubspec.yaml',out/'pubspec.yaml')
shutil.copytree(root/'lib',out/'lib',dirs_exist_ok=True)
shutil.rmtree(out/'test',ignore_errors=True)
manifest=out/'android/app/src/main/AndroidManifest.xml'
s=manifest.read_text(); s=s.replace('<application','<uses-permission android:name="android.permission.INTERNET" />\n    <application',1).replace('android:label="cprconnect"','android:label="CPR Connect"'); manifest.write_text(s)
# Firebase dependencies require a modern minSdk; avoid relying on generated default.
for f in (out/'android/app/build.gradle.kts',out/'android/app/build.gradle'):
    if f.exists():
        s=f.read_text().replace('minSdk = flutter.minSdkVersion','minSdk = 23').replace('minSdkVersion flutter.minSdkVersion','minSdkVersion 23'); f.write_text(s)
raw=os.environ.get('FIREBASE_ANDROID_JSON','').strip()
local=root/'google-services.json'
if not raw and local.exists(): raw=local.read_text()
config={}
if raw:
    d=json.loads(raw); info=d['project_info']; assert info['project_id']=='my-community-23a5b', 'Wrong Firebase project'
    client=next(c for c in d['client'] if c['client_info']['android_client_info']['package_name']=='com.damar.cprconnect')
    config={'FIREBASE_API_KEY':client['api_key'][0]['current_key'],'FIREBASE_APP_ID':client['client_info']['mobilesdk_app_id'],'FIREBASE_SENDER_ID':info['project_number']}
else:
    print('No Firebase Android configuration: APK will show local setup preview only.')
(out/'firebase_defines.json').write_text(json.dumps(config))
