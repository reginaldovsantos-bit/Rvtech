#!/usr/bin/env bash
set -Eeuo pipefail

OUT="${GITHUB_WORKSPACE}/test-output"
APK="${OUT}/RVTEC-1.8.7-debug.apk"
mkdir -p "$OUT"

adb wait-for-device
BOOT_READY=0
for attempt in $(seq 1 90); do
  BOOT_STATE="$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\\r' || true)"
  if [[ "$BOOT_STATE" == "1" ]] && adb shell pm list packages >/dev/null 2>&1; then
    BOOT_READY=1
    break
  fi
  echo "Aguardando Android/Package Manager (tentativa $attempt/90, boot=$BOOT_STATE)..."
  sleep 5
done

if [[ "$BOOT_READY" -ne 1 ]]; then
  echo "Android/Package Manager não ficou pronto após 450 segundos."
  adb shell getprop > "$OUT/boot-properties.txt" || true
  adb logcat -d -t 12000 > "$OUT/boot-logcat.txt" || true
  exit 1
fi

adb shell settings put global window_animation_scale 0 || true
adb shell settings put global transition_animation_scale 0 || true
adb shell settings put global animator_duration_scale 0 || true
test -s "$APK"
adb install -r "$APK"
adb shell monkey -p com.rvtec.manutencao 1
sleep 25
adb shell pm path com.rvtec.manutencao | tee "$OUT/install-path.txt"
adb shell pidof com.rvtec.manutencao | tee "$OUT/app-pid.txt"
adb logcat -d -t 12000 > "$OUT/logcat.txt"
if grep -Eq "FATAL EXCEPTION|Process: com\\.rvtec\\.manutencao.*has died" "$OUT/logcat.txt"; then
  echo "Crash detected during launch smoke test"
  exit 1
fi
adb shell screencap -p /sdcard/rvtec-home.png
adb pull /sdcard/rvtec-home.png "$OUT/home-screen.png"
adb uninstall com.rvtec.manutencao
echo "OK: APK instalado, iniciado, PID verificado, sem crash fatal no logcat."
