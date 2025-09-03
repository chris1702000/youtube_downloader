[app]
title = YouTube MP3 Downloader
package.name = ytmp3downloader
package.domain = com.tuonome

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 1.0

requirements = python3,kivy,yt-dlp,certifi,pycryptodome

# Permessi Android
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

android.api = 31
android.minapi = 21
android.ndk = 25b
android.sdk = 31

android.accept_sdk_license = True

[buildozer]
log_level = 2