# Using Checkson with a coding agent

Use the Checkson CLI to create checks, update their configuration and inspect
results. See https://checkson.io/llms.txt for an overview and documentation index.

## Setup

Follow the installation instructions in the [README](../README.md).

Check the installed version and available commands:

```bash
checkson version
checkson --help
```

Use command help before choosing flags, for example `checkson create --help`.

Sign in with `checkson login`. The user completes authorization in the browser.
For token authentication, see the README. Keep credentials out of source control
and logs.

## Create a check

Inspect existing checks and notification channels first:

```bash
checkson list
checkson channels list
```

Determine the Docker image, required environment variables, check interval and
notification channels. Reuse existing check code or images where appropriate.

For a custom image, follow the [quickstart](https://docs.checkson.io/quickstart/)
and [execution requirements](https://docs.checkson.io/). Test the container
locally before publishing it to a registry Checkson can access. Define the
executable with `ENTRYPOINT`. Exit code `0` means success; a nonzero exit code
means failure.

For repository layout and CI builds, see
[Usage with GitHub](https://docs.checkson.io/usage-with-github/).

```bash
checkson create CHECK \
  --docker-image IMAGE \
  --channel CHANNEL
```

Use `--env KEY=VALUE` for environment variables, `--check-interval` for the
interval in minutes and `--failure-threshold` for consecutive failures.
Repeat `--channel` for multiple channels. `--email` creates a new email channel.

`create` fails if the check already exists.

## Update a check

Read the current configuration:

```bash
checkson show CHECK
```

Create a JSON file containing all writable fields. Preserve values the user
has not asked to change. Use the complete example in the README.

```bash
checkson edit CHECK --file check.json
```

`edit` replaces the configuration. It does not merge fields. Do not pass the
`show` output directly: it includes status fields that `edit` rejects.

## Verify

```bash
checkson show CHECK
checkson runs CHECK
checkson logs CHECK
```

Check the configuration, then inspect a cloud run and its logs. Creating a
check does not mean it has run successfully. Report what was verified and
whether a cloud run is still pending.
