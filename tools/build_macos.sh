#!/bin/bash
# Builds AVD.app on this Mac and puts it in Applications (F19, D106~D111).
#   curl -fsSL https://raw.githubusercontent.com/metapbl/AVD/main/tools/build_macos.sh | bash
# In a source folder it builds that source, elsewhere it downloads the latest release.
# Running it again updates the app; settings stay in ~/Library/Application Support/AVD.
set -euo pipefail

PY_VERSION=3.13.17        # python.org installer, checked by its Developer ID signature
NODE_VERSION=26.15.1      # nodejs.org LTS installer, checked by its Developer ID signature
FFMPEG_VERSION=9.1        # evermeet.cx (Intel only): change the two SHA-256 values with it
FFMPEG_SHA256=9962f7b3c01af9ac89673c91df9ef998343a280ac0857c295e2d2a301820598a
FFPROBE_SHA256=fe81b028c213d6387a5c6b315692b3ceddcd31eb6dae55bbcae257a862573918
DATA="$HOME/Library/Application Support/AVD"

say() { printf '\n==> %s\n' "$1"; }
die() { printf '\nError: %s\n' "$1" >&2; exit 1; }

# Downloads a .pkg, checks who signed it, then installs it (asks for the Mac password).
install_pkg() {
    local url=$1 signer=$2 pkg
    pkg="$work/$(basename "$url")"
    curl -fL -o "$pkg" "$url"
    sig=$(pkgutil --check-signature "$pkg" || true)   # grep -q on a pipe can trip pipefail
    grep -q "Developer ID Installer: $signer" <<<"$sig" || die "$(basename "$url") is not signed by $signer."
    sudo installer -pkg "$pkg" -target /
}

main() {
    [ "$(uname -s)" = Darwin ] || die "This script is for macOS."
    [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 14 ] || die "macOS 14 or later is required."
    ! pgrep -xq AVD || die "Quit AVD first, then run this again."

    work=$(mktemp -d)
    trap 'rm -rf "$work"' EXIT

    if ! xcode-select -p >/dev/null 2>&1; then
        say "Installing Apple's Command Line Tools. Click Install in the window that opens."
        xcode-select --install || true
        until xcode-select -p >/dev/null 2>&1; do sleep 10; done
    fi

    # Look only where the app looks (main.py > add_macos_tool_dirs): a node or ffmpeg found
    # elsewhere (nvm, MacPorts, conda) would be skipped here but missing in the app.
    export PATH="$DATA/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"

    python=$(command -v python3.13 || true)
    if [ -z "$python" ]; then
        say "Installing Python $PY_VERSION from python.org. Enter your Mac password if asked."
        install_pkg "https://www.python.org/ftp/python/$PY_VERSION/python-$PY_VERSION-macos11.pkg" \
            "Python Software Foundation"
        python=/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13
    fi

    if ! command -v node >/dev/null; then
        say "Installing Node.js $NODE_VERSION from nodejs.org (YouTube needs it). Enter your Mac password if asked."
        install_pkg "https://nodejs.org/dist/v$NODE_VERSION/node-v$NODE_VERSION.pkg" "Node.js Foundation"
    fi

    if ! { command -v ffmpeg && command -v ffprobe; } >/dev/null; then
        say "Installing ffmpeg"
        if [ "$(uname -m)" = arm64 ]; then
            command -v brew >/dev/null || die "Install Homebrew from https://brew.sh first, then run this again."
            brew install ffmpeg
        else                                # Homebrew has no ready-made ffmpeg for Intel Macs (D111)
            mkdir -p "$DATA/bin"
            for tool in ffmpeg ffprobe; do
                curl -fL -o "$work/$tool.zip" "https://evermeet.cx/ffmpeg/$tool-$FFMPEG_VERSION.zip"
                sha=$FFMPEG_SHA256; [ $tool = ffmpeg ] || sha=$FFPROBE_SHA256
                echo "$sha  $work/$tool.zip" | shasum -a 256 -c - >/dev/null \
                    || die "$tool.zip is not the file this script was checked with."
                unzip -oq "$work/$tool.zip" -d "$DATA/bin"
            done
        fi
    fi

    if [ -f AVD.spec ]; then
        src=$PWD
    else
        tag=$(curl -fsSL https://api.github.com/repos/metapbl/AVD/releases/latest \
            | "$python" -c 'import json, sys; print(json.load(sys.stdin)["tag_name"])')
        say "Downloading AVD $tag"
        curl -fL "https://github.com/metapbl/AVD/archive/refs/tags/$tag.tar.gz" | tar xz -C "$work"
        src=$(echo "$work"/AVD-*)
    fi
    cd "$src"

    say "Installing the libraries (a few minutes)"
    "$python" -m venv "$work/venv"
    "$work/venv/bin/pip" install -q -r requirements.txt "$(grep '^pyinstaller==' requirements-dev.txt)"

    say "Building AVD.app"
    "$work/venv/bin/pyinstaller" --noconfirm --log-level WARN \
        --distpath "$work/dist" --workpath "$work/build" AVD.spec

    dest=/Applications
    [ -w "$dest" ] || dest=$HOME/Applications
    mkdir -p "$dest"
    rm -rf "$dest/AVD.app"
    ditto "$work/dist/AVD.app" "$dest/AVD.app"
    say "Done: $dest/AVD.app"
    open "$dest/AVD.app"
}

main </dev/null
