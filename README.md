# checkson-cli

A command-line interface for [Checkson](https://checkson.io)

[![Build Status](https://github.com/checkson-io/checkson-cli/workflows/Lint%20%2F%20Test%20%2F%20IT/badge.svg?branch=main)](https://github.com/checkson-io/checkson-cli/actions)

[![asciicast](https://asciinema.org/a/sa694VnwgjjvxsvBIEecJWbEx.svg)](https://asciinema.org/a/sa694VnwgjjvxsvBIEecJWbEx)

## Installation

Available for Linux, macOS and Windows. Download the package for your operating
system and architecture from the [latest release](https://github.com/checkson-io/checkson-cli/releases/latest).

### macOS / Linux install script

Download and run the installer:

```bash
curl -fsSL https://raw.githubusercontent.com/checkson-io/checkson-cli/main/install.sh | sh
```

The script downloads the latest release, verifies its SHA256 checksum and installs
`checkson` in `~/.local/bin`. Add this directory to your `PATH` if needed.
Requires `curl`, `tar` and either `sha256sum` or `shasum`.

To choose a version or installation directory, download the script first:

```bash
curl -fsSL https://raw.githubusercontent.com/checkson-io/checkson-cli/main/install.sh -o install.sh
CHECKSON_VERSION=1.0.18 CHECKSON_INSTALL_DIR="$HOME/.local/bin" sh install.sh
```

### Ubuntu / Debian

Download the newest .deb package for your architecture from the [releases page](https://github.com/checkson-io/checkson-cli/releases).

Install the downloaded package. Replace the filename with the one you downloaded:

```bash
sudo apt install ./checkson-cli_VERSION_linux_ARCH.deb
```

### Snap

```
sudo snap install checkson
```

### macOS / Linux

Download the .tar.gz archive for your operating system and architecture from the
releases page. Extract it and move the `checkson` binary to a directory on your
`PATH`, for example `/usr/local/bin`.

### Windows

Download the Windows archive for your architecture from the releases page.
Extract it and add the directory containing `checkson.exe` to your `PATH`.

### Check installation

```bash
checkson version
```

## Usage

For all available commands and flags, use `checkson --help` or command help such
as `checkson create --help`.

### Login to Checkson

```bash
checkson login
```

You will be asked to login on https://app.checkson.io and to authorize the CLI.

You can also login with a personal access token created in the web app:

```bash
checkson login --personal-access-token "$CHECKSON_TOKEN"
```

Set `CHECKSON_TOKEN` to your token before running this command. Do not store the
token in source control.


### List checks

This shows the status of all checks:

```bash
checkson list
```

### Create check

A check runs a Docker image on a recurring schedule. The image must be available
in a container registry. See the [quickstart](https://docs.checkson.io/quickstart/)
for implementing and publishing your own check.

This creates a new check that checks a website for SSL/TLS errors and sends
an email if a problem is found:

```bash
checkson create new-check \
  --docker-image ghcr.io/checkson-io/checkson-testssl-check:main \
  --env URL=https://yourwebsite.com \
  --email me@example.com
```

The `--email` option also creates an email notification channel for this check.
To use an existing channel, pass `--channel CHANNEL` instead. Repeat `--channel`
to use more than one channel.

The default check interval is 10 minutes. Use `--check-interval` to change it and
`--failure-threshold` to set how many consecutive failed runs make a check critical.

### Edit a check

`create` fails if the check already exists. To replace an existing check's
configuration, supply every writable property in a JSON file:

```json
{
  "dockerImage": "ghcr.io/checkson-io/checkson-testssl-check:main",
  "enabled": true,
  "dockerCredentials": null,
  "checkIntervalInMinutes": 10,
  "environment": {"URL": "https://yourwebsite.com"},
  "description": "",
  "failureThreshold": 1,
  "notificationChannels": []
}
```

```bash
checkson edit new-check --file check.json
```

Use `checkson show new-check` to read the current configuration before editing.
Keep the values you do not want to change. The output also contains status fields
which must not be included in the configuration file.

All fields are required; omitted properties are rejected. This replaces the
configuration without merging existing settings. Use `null` for unused Docker
credentials, `{}` for no environment variables, and `[]` for no notification
channels. Private images require a credentials object with `username` and `password`.

### Show check details

This shows details of the given check:

```bash
checkson show new-check
```

### List check runs

This shows runs of the given check:

```bash
checkson runs new-check
```

Omit the check name to show runs of all checks.

### Show run logs

This shows the log output of the most recent run:

```bash
checkson logs new-check
```

To show logs of a specific run, pass its ID from `checkson runs`:

```bash
checkson logs new-check RUN_ID
```

### Notification channels

List existing notification channels:

```bash
checkson channels list
```

Show the configuration of a channel:

```bash
checkson channels show alerts
```

Create or update an email notification channel:

```bash
checkson channels create alerts --type email --email me@example.com
```

Use it when creating a check:

```bash
checkson create new-check \
  --docker-image ghcr.io/checkson-io/checkson-testssl-check:main \
  --env URL=https://yourwebsite.com \
  --channel alerts
```

### Usage with coding agents

See the [agent guide](docs/agent-guide.md) for setting up checks, updating their
configuration and inspecting results with a coding agent.

## Origin

This command line tool is partly based on [kafkactl](https://github.com/deviceinsight/kafkactl)

## Development

* Install Go 1.26 or later (CI uses Go 1.27.4).
* Install [golangci-lint](https://golangci-lint.run/usage/install/#local-installation)

## Releasing

In order to release a new version, do the following:

```
git tag -a v1.0.16 -m "v1.0.16"
git push origin v1.0.16
```
