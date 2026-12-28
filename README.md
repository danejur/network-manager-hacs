# Home Network Manager for Home Assistant

Every computer that the network manager tracks,
as a Home Assistant device with a sensor per value: state, CPU, memory, disks, GPUs, temperatures, logged-in users,
addresses, pending updates, reboot required, what a media player plays, and more. Buttons wake, sleep, restart or shut
down a computer and turn its display off or on.

Home Assistant connects out to the network manager with a key; the network manager pushes the full list over that
WebSocket on connect and then at the push interval set under Admin → Settings (`local_push`, no polling).

## Install

1. HACS → ⋮ → Custom repositories → add this repository as **Integration** → download **Home Network Manager** →
   restart Home Assistant.
2. In Home Network Manager, open **Admin → Settings → Home Assistant** and select **Create key**. The key is shown
   once.
3. In Home Assistant, **Settings → Devices & services → Add integration → Home Network Manager**, then enter the
   server URL (the address you open the network manager at) and the key.

Replacing or removing the key in the network manager disconnects Home Assistant at once; it then asks for the new key
under Settings → Devices & services.

## What you get

- One device per computer, under the server's own device. LXC containers are left out: only actual devices show.
- A sensor per data point, named by the server. A value the server doesn't have right now (CPU of a computer that is
  off, say) shows unavailable. New data points appear on the next push.
- A button per power action: **Wake**, **Sleep**, **Hibernate**, **Restart**, **Shut down**, and **Turn off display** /
  **Wake display** on a computer with a monitor and a Plasma session. A button shows unavailable while its action can't
  run (Wake while the computer is on, the others while it isn't), and the ones disabled for a computer in the network
  manager don't appear. A press starts the action at once, without a confirmation; if the network manager refuses it
  (the computer went offline, say), Home Assistant shows why. The network manager's History lists the run as started by
  Home Assistant.
- On the server device: **Connected** and **Last update**.
- A computer deleted in the network manager is removed from Home Assistant on the next push.

## Card

The integration serves a Lovelace card and loads it on every dashboard; nothing to add under Resources. Add it from
the card picker (**Network Manager computer**) or in YAML:

```yaml
type: custom:network-manager-computer-card
device: Gaming PC  # the device's name or id; the visual editor picks it from a list
name: Gaming       # optional title
```

It shows the computer's state, CPU, memory and root disk use, CPU and GPU temperatures, time since boot, what a media
player plays, and chips for pending updates, a required reboot and an outdated agent. A row of power actions lists the ones that
can run now; each opens its button, where **Press** runs it. Live values disappear while the
computer isn't online. Every part opens its entity. The card finds entities by data point, so renaming an entity doesn't break it. After an update
of the integration, reload the browser to get the new card.

The integration ships its own icon (`custom_components/home_network_manager/brand/`), which Home Assistant 2026.10
and newer shows on its integration and device pages.

Diagnostics (Settings → Devices & services → ⋮ → Download diagnostics) include the last snapshot, with the key
redacted.

## Development

```sh
python3.14 -m venv .venv && .venv/bin/pip install -r requirements_test.txt
# Hold the dependencies Home Assistant leaves open to the versions its release pins:
.venv/bin/pip install -c "$(.venv/bin/python -c 'import homeassistant, pathlib; print(pathlib.Path(homeassistant.__file__).parent / "package_constraints.txt")')" -r requirements_test.txt
.venv/bin/ruff format --check custom_components tests && .venv/bin/ruff check custom_components tests
.venv/bin/mypy custom_components && .venv/bin/pytest tests
```

This repository is published automatically from the network manager's own repository; changes made here are
overwritten by the next release.
