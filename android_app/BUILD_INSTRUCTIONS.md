# ANDROID APPLICATION BUILD INSTRUCTIONS

**Gradle Version:** 8.2+  
**Kotlin Version:** 1.9.22  
**JDK Version:** Java 17 OpenJDK  

---

## 1. Building the APK via Command Line

From the project root or `android_app/` directory:

```bash
# Clean project
./gradlew clean

# Build Debug APK
./gradlew assembleDebug
```

The compiled APK file will be generated at:
```text
android_app/app/build/outputs/apk/debug/app-debug.apk
```

---

## 2. Installing on Physical Android Device

Connect your physical Android smartphone via USB with USB Debugging enabled, then run:

```bash
adb install android_app/app/build/outputs/apk/debug/app-debug.apk
```

---

## 3. Opening in Android Studio

1. Open Android Studio.
2. Select **Open** and select the `android_app` directory.
3. Allow Gradle sync to finish.
4. Select target device (Physical Device or Emulator) and click **Run (Shift + F10)**.
