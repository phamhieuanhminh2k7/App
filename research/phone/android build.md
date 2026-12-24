# Building the phone page into an Android app (23 December 2026)

Nothing was built or run as an app yet. No Android licence was accepted. No Windows setting was changed, no
administrator rights used, nothing committed to git.

## The PC
- Node 26.15.1, npm 11.21.3. No Java on the PATH (only the Minecraft kit's JDK 25, not used).
- Free disk: about 155 GB. Memory: 34 GB. Processor: AMD Ryzen 5 5600GT.
- **The emulator cannot be sped up on this PC today.** `HypervisorPresent : False`; `systeminfo` says
  `Virtualization Enabled In Firmware: No` (the processor can do it: the other three lines are Yes).
  `Get-CimInstance Win32_OptionalFeature` shows HypervisorPlatform and VirtualMachinePlatform disabled
  (`Get-WindowsOptionalFeature` refused: needs administrator). Without acceleration the x86_64 emulator is unusable.
- The owner's steps, if he wants the emulator (it is his brother's PC, so ask the brother too):
  1. Restart into the BIOS and switch on **SVM Mode** (AMD virtualization).
  2. In Windows, "Turn Windows features on or off": tick **Windows Hypervisor Platform**, restart (needs administrator).
- Without that: build the APK on this PC (needs no acceleration) and install it on a real Android phone. Then the
  emulator and the system image below are not needed (saves about 2.2 GB).

## Downloaded (all in `C:\Users\Quan\android-kit`; delete the folder to remove everything)
| What | From | Size | Check |
|---|---|---|---|
| Temurin JDK 21.0.13.1+2 ZIP | github.com/adoptium/temurin21-binaries | 205,447,663 bytes | SHA-256 matches Adoptium's `bbebea14...4fbf2` |
| `commandlinetools-win-17093898_latest.zip` | dl.google.com/android/repository | 148,405,829 bytes | size and SHA-1 `967ec3b3...a1ce` match Google's `repository2-3.xml` |

Unpacked: `android-kit\jdk\jdk-21.0.13.1+2` and `android-kit\sdk\cmdline-tools\latest`. The ZIPs are kept in
`downloads\`; `npm-cache\` is there too. About 880 MB together now.

**To know:** on developer.android.com/studio the download button asks to tick the licence first. The file was fetched by
its direct address, so nothing was ticked. Only `java --version` was run; none of Google's tools was run.

## The app project: `phone/android/`
Capacitor 9.2.1, name "Lead", id `app.lead.phone`, the Android project in `phone/android/android/`.
`node build.mjs` fills `www/` from `phone/h/` and `phone/api.js` and changes `../api.js` to `api.js`.
Commands used (from `phone/android/`, Git Bash):

    export npm_config_cache="C:/Users/Quan/android-kit/npm-cache" CI=1
    npm init -y
    npm install @capacitor/core@9.2.1 @capacitor/android@9.2.1
    npm install -D @capacitor/cli@9.2.1
    node build.mjs
    npx cap init Lead app.lead.phone --web-dir www
    npx cap add android
    npx cap sync android

Capacitor made `%APPDATA%\capacitor` (one settings file); it was deleted afterwards.
`npm audit` reports 5 "high" items, all one library (`plist`) inside the build tool, not inside the app. Left as is.

## What did not go as planned
- `unzip` is not in Git Bash: unpacked with Windows' `tar.exe`.
- Capacitor 9 wants **Android SDK 37** (`compileSdk` 37, Android Gradle plugin 9.4.1, Gradle 9.8.2, Java 21), not 35.
  So the platform and build tools below are 37.0 and 36.0.0. The emulator's Android can stay 35 (the app runs from
  Android 8 up).
- The app folder's path has accents and lies in OneDrive. The Android plugin usually refuses such a path on Windows,
  so Gradle is to run on a copy in `android-kit\app` (step 3 below).

## The licence that waits for the owner's yes
**Android Software Development Kit License Agreement** (dated 28 April 2026): https://developer.android.com/studio/terms

## After his yes (PowerShell, started in the app's folder; the settings last only for that window)

    $env:JAVA_HOME = 'C:\Users\Quan\android-kit\jdk\jdk-21.0.13.1+2'
    $env:ANDROID_HOME = 'C:\Users\Quan\android-kit\sdk'
    $env:ANDROID_USER_HOME = 'C:\Users\Quan\android-kit\android-home'
    $env:ANDROID_AVD_HOME = 'C:\Users\Quan\android-kit\android-home\avd'
    $env:GRADLE_USER_HOME = 'C:\Users\Quan\android-kit\gradle'
    $tools = "$env:ANDROID_HOME\cmdline-tools\latest\bin"

1. The packages (it shows the licence and asks; answer only after his yes):

        & "$tools\sdkmanager.bat" "platform-tools" "platforms;android-37.0" "build-tools;36.0.0" "emulator" "system-images;android-35;google_apis;x86_64"

2. The phone for the emulator (only if acceleration is on):

        & "$tools\avdmanager.bat" create avd -n lead -k "system-images;android-35;google_apis;x86_64" -d pixel_7

3. Build the app:

        node phone\android\build.mjs
        Push-Location phone\android; npx cap sync android; Pop-Location
        robocopy phone\android C:\Users\Quan\android-kit\app /MIR
        Push-Location C:\Users\Quan\android-kit\app\android; .\gradlew.bat --no-daemon assembleDebug; Pop-Location

   The APK: `C:\Users\Quan\android-kit\app\android\app\build\outputs\apk\debug\app-debug.apk`

4. Run it on the emulator, then close everything:

        Start-Process "$env:ANDROID_HOME\emulator\emulator.exe" -ArgumentList '-avd','lead'
        & "$env:ANDROID_HOME\platform-tools\adb.exe" wait-for-device
        & "$env:ANDROID_HOME\platform-tools\adb.exe" install -r C:\Users\Quan\android-kit\app\android\app\build\outputs\apk\debug\app-debug.apk
        & "$env:ANDROID_HOME\platform-tools\adb.exe" shell am start -n app.lead.phone/.MainActivity
        & "$env:ANDROID_HOME\platform-tools\adb.exe" emu kill
        & "$env:ANDROID_HOME\platform-tools\adb.exe" kill-server

   (`install` may have to wait until the emulator has finished starting.)

## Expected downloads after the yes (sizes from Google's package lists)
| Package | Download |
|---|---|
| platform-tools | 8 MB |
| platforms;android-37.0 | 67 MB |
| build-tools;36.0.0 | 59 MB |
| emulator | 457 MB |
| system-images;android-35;google_apis;x86_64 | 1,739 MB |
| **Together** | **about 2.3 GB** (more on disk once unpacked; not measured) |

The first Gradle build also downloads Gradle 9.8.2 and libraries (several hundred MB, a guess).

## Not tried yet
- The app shows the made-up data. Talking to the real PC needs more: inside the app the page is served as `https://`,
  so Android will block the PC's plain `http://` door until that is set up.
- Android's Back button, the keyboard and the screen edges have not been tested in the app.
