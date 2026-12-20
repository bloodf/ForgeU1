# 17-feature-sudo-shim tests

`sudo_shim_test.py` is a stdlib-only behavioural harness for the sudo
shim (issue #783). It compiles the real `src/sudo-shim.c` natively.
The power targets are a compiled recorder (compile-time overrides
`SUDO_SHIM_REBOOT` / `SUDO_SHIM_POWEROFF` / `SUDO_SHIM_HALT`), so no
case can reboot the machine running the harness.

The recorder reproduces how BusyBox runs `reboot`, `poweroff` and
`halt`: they are `BB_SUID_DROP` applets, so when the real uid is not 0
BusyBox switches to the real uid and gid first (`libbb/appletlib.c`,
`check_suid`). The recorder then logs the ids, `PATH`, working
directory and whether a variable from the caller leaked through.

The shim is built with `SUDO_SHIM_TESTING`, `SUDO_SHIM_GATE_FILE` and
`SUDO_SHIM_GATE_UID` so the gate file can live in the temporary
directory and be owned by the test user. A real build always checks
`/run/host-power-actions.enabled` owned by root. It uses Linux-only
calls (`clearenv`, `setresuid`), so on macOS run it in a container,
for example `docker run --rm -v "$PWD":/w:ro -w /w gcc:latest python3 -B
overlays/firmware-extended/17-feature-sudo-shim/test/sudo_shim_test.py`.

Run it:

```bash
# Dispatch, gate file and init script cases
python3 sudo_shim_test.py
# -> 49 passed, 0 failed

# As root, also the privilege cases: setuid root:<group> 4750 install,
# separate service / other / outsider accounts, missing setuid bit
sudo python3 sudo_shim_test.py
# -> 57 passed, 0 failed
```

The privilege cases are skipped where setuid is not honoured (a
`nosuid` mount or `no_new_privs`, as in some sandboxed VMs); the
harness probes for that with a separate setuid program first.

The previous version of the shim kept the caller's real uid. Against
the privilege cases it fails: the recorder runs as the service
account, not root, with the caller's environment, and exits 0, so
Moonraker would see no error while the printer stays up.

## On the printer

The harness cannot run the real BusyBox targets. On an idle U1 with
this build installed:

```sh
ls -l /usr/bin/sudo                  # -rwsr-x--- root lava
su -s /bin/sh lava -c 'busybox id'   # no euid=0: BusyBox drops privileges
su -s /bin/sh lava -c '/usr/bin/sudo systemctl status x'   # refused, exit 1
logread | grep sudo-shim             # or /oem/printer_data/logs/syslog
```

With `[web] host_power_actions = false` the same call prints
`host power actions disabled`. Then trigger Fluidd → Host → Reboot, and after it is back, Fluidd →
Host → Shutdown. Each must act and log
`sudo-shim[…]: uid 1000: … requested, running /sbin/…` to syslog.
