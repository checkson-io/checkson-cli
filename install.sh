#!/bin/sh
# Install the Checkson CLI from GitHub releases.
set -eu

main() {
    fail() { printf 'checkson: %s\n' "$*" >&2; exit 1; }
    for tool in curl tar awk mktemp; do
        command -v "$tool" >/dev/null 2>&1 || fail "Required command not found: $tool"
    done

    case "$(uname -s)" in
        Linux) os=linux ;;
        Darwin) os=darwin ;;
        *) fail 'Only Linux and macOS are supported.' ;;
    esac
    case "$(uname -m)" in
        x86_64|amd64) arch=amd64 ;;
        arm64|aarch64) arch=arm64 ;;
        i386|i486|i586|i686) arch=386 ;;
        *) fail 'Unsupported CPU architecture.' ;;
    esac
    [ "$os/$arch" != darwin/386 ] || fail '32-bit macOS is not supported.'

    if command -v sha256sum >/dev/null 2>&1; then
        hash_tool=sha256sum
    elif command -v shasum >/dev/null 2>&1; then
        hash_tool=shasum
    else
        fail 'Required command not found: sha256sum or shasum'
    fi

    download() {
        curl --fail --silent --show-error --location --retry 3 \
            --proto '=https' --proto-redir '=https' "$@"
    }
    repo=https://github.com/checkson-io/checkson-cli
    version=${CHECKSON_VERSION:-}
    if [ -z "$version" ]; then
        release_url=$(download --output /dev/null --write-out '%{url_effective}' "$repo/releases/latest") \
            || fail 'Could not find the latest release.'
        case "$release_url" in
            "$repo/releases/tag/"*) version=${release_url##*/} ;;
            *) fail 'Unexpected release URL.' ;;
        esac
    fi
    version=${version#v}
    printf '%s\n' "$version" | LC_ALL=C awk '
        /^[0-9]+\.[0-9]+\.[0-9]+$/ { valid=1 }
        END { exit !valid }
    ' || fail 'Expected a version such as 1.0.18 or v1.0.18.'

    install_dir=${CHECKSON_INSTALL_DIR:-"$HOME/.local/bin"}
    mkdir -p "$install_dir" || fail "Could not create $install_dir"
    [ ! -d "$install_dir/checkson" ] || fail "$install_dir/checkson is a directory."
    tmp_dir=$(mktemp -d) || fail 'Could not create a temporary directory.'
    staged_binary=
    trap 'rm -rf "$tmp_dir"; if [ -n "$staged_binary" ]; then rm -f "$staged_binary"; fi' 0
    trap 'exit 1' HUP INT TERM

    archive=checkson-cli_${version}_${os}_${arch}.tar.gz
    base_url=$repo/releases/download/v$version
    printf 'Downloading Checkson %s for %s/%s...\n' "$version" "$os" "$arch"
    download --output "$tmp_dir/$archive" "$base_url/$archive" \
        || fail 'Could not download the release archive.'
    download --output "$tmp_dir/checksums.txt" "$base_url/checksums.txt" \
        || fail 'Could not download checksums.txt.'
    expected=$(awk -v name="$archive" '$2 == name { print $1; count++ } END { if (count != 1) exit 1 }' "$tmp_dir/checksums.txt") \
        || fail 'Expected exactly one checksum for the release archive.'
    if [ "$hash_tool" = sha256sum ]; then
        actual=$(sha256sum "$tmp_dir/$archive")
    else
        actual=$(shasum -a 256 "$tmp_dir/$archive")
    fi
    actual=${actual%% *}
    [ "$expected" = "$actual" ] || fail 'Archive checksum does not match.'

    tar -xzf "$tmp_dir/$archive" -C "$tmp_dir" checkson \
        || fail 'Could not extract the checkson binary.'
    [ -f "$tmp_dir/checkson" ] && [ ! -L "$tmp_dir/checkson" ] \
        || fail 'The archive does not contain a regular checkson binary.'
    staged_binary=$(mktemp "$install_dir/.checkson.XXXXXXXX") \
        || fail "Cannot write to $install_dir"
    cp "$tmp_dir/checkson" "$staged_binary"
    chmod 755 "$staged_binary"
    mv -f "$staged_binary" "$install_dir/checkson"
    staged_binary=
    printf 'Installed Checkson %s to %s/checkson\n' "$version" "$install_dir"
    case ":${PATH:-}:" in
        *":$install_dir:"*) printf 'Run checkson version to check the installation.\n' ;;
        *) printf 'Add %s to your PATH, then run checkson version.\n' "$install_dir" ;;
    esac
}

main "$@"
