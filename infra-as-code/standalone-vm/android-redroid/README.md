# Android device in a container (redroid)

The lab VM runs Android 13 in a docker container ([redroid](https://github.com/remote-android/redroid-doc)).
The HCM field worker app runs in this Android device. You operate the device in a browser.

- Address: `https://hcm-lab.digit.org/android/`
- The page asks for a user name and a password. Both are in the file `~/hcm-secrets-backup/android-screen.txt` on the VM.
- The device and the HCM server are on the same VM. Thus the device is available only when the VM runs.

## Parts

| Part | Function |
|---|---|
| Kernel module `binder_linux` | Android needs it. The files `/etc/modules-load.d/redroid.conf` and `/etc/modprobe.d/redroid.conf` load it at each start. |
| File `/etc/modules-load.d/hcm-kube-netfilter.conf` | Loads the network modules for the cluster at each start, before Docker starts. Refer to [hcm-kube-netfilter.conf](hcm-kube-netfilter.conf). |
| Container `redroid` | Image `redroid/redroid:13.0.0-latest`. Its data is in `~/redroid/data`. [run-redroid.sh](run-redroid.sh) creates it with a changed `init.rc`. The adb port 5555 is open only on localhost. |
| Container `ws-scrcpy` | Shows the screen in a browser on port 8000. The image comes from [Dockerfile](Dockerfile). |
| `android-screen-ingress.yaml` (in `extra-manifests`) | Publishes port 8000 at `/android/` with basic authentication. |
| [setup-device.sh](setup-device.sh) | Sets a test GPS position (Chibuto, Mozambique) and keeps the screen on. Cron runs it at each start of the VM. |

## Procedure to install the device again

1. Load the kernel module:
   ```bash
   sudo modprobe binder_linux devices="binder,hwbinder,vndbinder"
   echo binder_linux | sudo tee /etc/modules-load.d/redroid.conf
   echo "options binder_linux devices=binder,hwbinder,vndbinder" | sudo tee /etc/modprobe.d/redroid.conf
   ```
2. Load the network modules for the cluster. **Do this step before you start Android.**
   ```bash
   sudo install -m 644 hcm-kube-netfilter.conf /etc/modules-load.d/hcm-kube-netfilter.conf
   sudo systemctl restart systemd-modules-load
   ```
   This list is a second protection. Step 3 removes the cause.
3. Start Android with [run-redroid.sh](run-redroid.sh). **Do not start the image with a plain `docker run`.**
   ```bash
   cp run-redroid.sh ~/redroid/ && ~/redroid/run-redroid.sh
   ```
   The `init.rc` file of Android clears the kernel setting `kernel.modprobe` of the VM. The kernel then cannot load modules on demand.
   On 15 Dec 2026, `kube-proxy` failed for this reason and the HCM site did not open.
   The script makes a copy of `init.rc` without that line and mounts it in the container.
   Check: `cat /proc/sys/kernel/modprobe` shows `/sbin/modprobe`.
4. Build and start the screen viewer:
   ```bash
   docker build -t lab/ws-scrcpy:1 ~/redroid/ws-scrcpy
   docker run -d --name ws-scrcpy --restart unless-stopped --network host lab/ws-scrcpy:1 sh -c "adb start-server; exec node index.js"
   ```
5. Create the password secret `egov/android-screen-auth` with `htpasswd`. Then apply `android-screen-ingress.yaml`.
6. Run `setup-device.sh`.

## Procedure to install a new APK

1. Get the artifact `hcm-lab-apk` from the workflow "Android APK for the lab" in the app repository.
2. Copy `hcm-lab.apk` to the VM folder `~/redroid/apk/`.
3. Install it:
   ```bash
   docker cp ~/redroid/apk/hcm-lab.apk ws-scrcpy:/tmp/hcm-lab.apk
   docker exec ws-scrcpy adb -s emulator-5554 uninstall com.digit.hcm
   docker exec ws-scrcpy adb -s emulator-5554 install /tmp/hcm-lab.apk
   ```

Each build has a different signing key, thus you must remove the old app first. This also removes the login and the local data of the app.

## Limits

- The device has no camera and no Google Play services. QR scans and push notifications do not work.
- The GPS position is a fixed test position.
- The network of the device is Ethernet, not Wi-Fi. The app accepts Ethernet as an internet connection only from the build of 14 Dec 2026.
- The AWS firewall does not let ports 8000 and 5555 through from the internet. Do not open them.
