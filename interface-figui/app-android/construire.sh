#!/usr/bin/env bash
# Construit l'APK, sans Android Studio ni Gradle (Ubuntu/Debian) :
#   apt install aapt apksigner zipalign dalvik-exchange android-framework-res openjdk-21-jdk-headless
#   ANDROID_JAR=…/android.jar CLE=…/cle.jks MOT_DE_PASSE=… ./construire.sh index.html.gz sortie.apk
# ANDROID_JAR : org.robolectric:android-all:15-robolectric-14663667-2 (Maven Central) ou celui du SDK.
# CLE : toujours la même, sinon Android refuse la mise à jour. Elle n'est pas dans ce dépôt.
set -euo pipefail
PAGE=$(realpath "$1"); SORTIE=$(realpath -m "$2")
cd "$(dirname "$0")"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T"/{classes,assets,res}
gzip -dc "$PAGE" > "$T/assets/index.html"
aapt2 compile --dir res -o "$T/res.zip"
aapt2 link -I /usr/share/android-framework-res/framework-res.apk --manifest AndroidManifest.xml -A "$T/assets" -o "$T/base.apk" "$T/res.zip"
javac -nowarn -encoding UTF-8 --release 8 -cp "$ANDROID_JAR" -d "$T/classes" $(find src -name '*.java')
dalvik-exchange --dex --min-sdk-version=26 --output="$T/classes.dex" "$T/classes"
(cd "$T" && zip -q base.apk classes.dex)
zipalign -f 4 "$T/base.apk" "$T/aligne.apk"
apksigner sign --ks "$CLE" --ks-pass env:MOT_DE_PASSE --out "$SORTIE" "$T/aligne.apk"
apksigner verify --min-sdk-version 26 "$SORTIE"
ls -l "$SORTIE"
