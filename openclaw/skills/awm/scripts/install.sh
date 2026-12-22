#!/bin/sh
# Installs the awm command line on macOS (part of the awm agent skill; install.ps1 is the Windows version).
#
# Usage: sh install.sh [--source auto|gitlab|coordinator] [--install-dir DIR] [--no-path-update]
#
# Where the program comes from (the defaults are in ../awm.json):
#   gitlab       a shallow git clone of the "releases" branch of the awm repository, using the git authentication you
#                already use for it (your SSH key or a credential helper): no extra token. Tries each URL in "repos"
#                in turn and never prompts (GIT_TERMINAL_PROMPT=0, ssh BatchMode).
#   coordinator  https://<coordinator>/dist/: the coordinator's certificate is checked against the fingerprint, then the
#                download is pinned to that certificate's public key (the certificate is self-signed, there is no CA).
#   auto         gitlab first, then the coordinator (the default).
# Either way the program is checked against the .sha256 published next to it. Installs to ~/.local/bin/awm and adds
# that directory to PATH in ~/.zprofile (new terminals only). Prints one JSON line:
#   {"awm": "<full path>", "version": "...", "source": "gitlab|coordinator", "from": "...", "pathUpdated": true|false,
#    "coordinator": "...", "login": "<command>"}
set -eu

here=$(cd "$(dirname "$0")" && pwd)
cfg="$here/../awm.json"
source_opt=auto
install_dir="$HOME/.local/bin"
path_update=1
while [ $# -gt 0 ]; do
  case "$1" in
    --source) source_opt=$2; shift 2 ;;
    --install-dir) install_dir=$2; shift 2 ;;
    --no-path-update) path_update=0; shift ;;
    *) echo "unknown option $1 (use --source auto|gitlab|coordinator, --install-dir DIR, --no-path-update)" >&2; exit 2 ;;
  esac
done
case "$source_opt" in auto|gitlab|coordinator) ;; *) echo "--source must be auto, gitlab or coordinator" >&2; exit 2 ;; esac

# plutil reads JSON too, so this needs nothing beyond macOS itself
json() { plutil -extract "$1" raw -o - "$cfg" 2>/dev/null || true; }
coordinator=$(json coordinator | sed 's:/*$::')
fingerprint=$(json fingerprint | tr 'A-F' 'a-f' | tr -d ': ')
branch=$(json releaseBranch)
[ -n "$branch" ] || branch=releases

case "$(uname -m)" in
  arm64) arch=arm64 ;;
  x86_64) arch=amd64 ;;
  *) echo "unsupported machine $(uname -m)" >&2; exit 1 ;;
esac
name="awm-darwin-$arch"

mkdir -p "$install_dir"
target="$install_dir/awm"
tmp="$target.download"
sum="$target.sha256.download"
work=$(mktemp -d)
trap 'rm -rf "$work" "$tmp" "$sum"' EXIT
notes=""
note() { notes="$notes${notes:+; }$1"; }
from=""

from_gitlab() {
  if ! command -v git >/dev/null 2>&1; then note "git is not installed"; return 1; fi
  if [ -z "${GIT_SSH_COMMAND:-}" ] && [ -z "$(git config --get core.sshCommand 2>/dev/null || true)" ]; then
    GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=20"
    export GIT_SSH_COMMAND
  fi
  i=0
  while :; do
    url=$(json "repos.$i")
    [ -n "$url" ] || break
    i=$((i + 1))
    dir="$work/repo$i"
    if GIT_TERMINAL_PROMPT=0 git -c core.autocrlf=false clone --quiet --depth 1 --single-branch --branch "$branch" "$url" "$dir" >"$work/git.log" 2>&1 &&
      [ -f "$dir/$name" ] && [ -f "$dir/$name.sha256" ]; then
      cp "$dir/$name.sha256" "$sum"
      cp "$dir/$name" "$tmp"
      from=$url
      return 0
    fi
    note "git clone $url failed: $(grep -E '^(fatal|error|remote):' "$work/git.log" | tail -1)"
  done
  [ "$i" -gt 0 ] || note "no repository in awm.json"
  return 1
}

from_coordinator() {
  case "$coordinator" in
    https://*) ;;
    *) note "no coordinator in awm.json"; return 1 ;;
  esac
  hostport=${coordinator#https://}
  host=${hostport%:*}
  if [ -n "$fingerprint" ]; then
    # a self-signed coordinator: check the certificate against the fingerprint, then pin its public key
    if ! openssl s_client -connect "$hostport" -servername "$host" </dev/null 2>/dev/null | openssl x509 -outform DER >"$work/cert.der" 2>/dev/null; then
      note "cannot reach $coordinator"
      return 1
    fi
    got=$(shasum -a 256 "$work/cert.der" | cut -d' ' -f1)
    if [ "$got" != "$fingerprint" ]; then
      note "the coordinator's certificate does not match the fingerprint (wrong coordinator, or its certificate was renewed and the skill needs the new fingerprint)"
      return 1
    fi
    pin=$(openssl x509 -inform DER -in "$work/cert.der" -pubkey -noout | openssl pkey -pubin -outform DER 2>/dev/null | openssl dgst -sha256 -binary | base64)
    get="curl -fsS -k --pinnedpubkey sha256//$pin"
  else
    # a company certificate: the usual check against the system trust store, nothing pinned
    get="curl -fsS"
  fi
  if $get -o "$sum" "$coordinator/dist/$name.sha256" &&
    $get -o "$tmp" "$coordinator/dist/$name"; then
    from=$coordinator
    return 0
  fi
  note "download from $coordinator/dist/$name failed"
  return 1
}

via=""
if [ "$source_opt" != coordinator ] && from_gitlab; then via=gitlab; fi
if [ -z "$via" ] && [ "$source_opt" != gitlab ] && from_coordinator; then via=coordinator; fi
if [ -z "$via" ]; then
  echo "could not get awm: $notes" >&2
  exit 1
fi
expected=$(awk '{print tolower($1)}' "$sum")
actual=$(shasum -a 256 "$tmp" | cut -d' ' -f1)
if [ "$expected" != "$actual" ]; then
  echo "checksum mismatch for $name from $from (expected $expected, got $actual)" >&2
  exit 1
fi
chmod 755 "$tmp"
xattr -d com.apple.quarantine "$tmp" 2>/dev/null || true
mv -f "$tmp" "$target"

path_updated=false
if [ "$path_update" = 1 ]; then
  case ":$PATH:" in
    *":$install_dir:"*) ;;
    *)
      profile="$HOME/.zprofile"
      line="export PATH=\"$install_dir:\$PATH\""
      if ! grep -qsF "$line" "$profile"; then
        printf '\n# awm\n%s\n' "$line" >>"$profile"
        path_updated=true
      fi
      ;;
  esac
fi
# 把协调器记进客户端配置（令牌留空）：之后直接 awm login 就行，不用再带地址
cfg="${AWM_CONFIG:-$HOME/.awm/config.json}"
if [ ! -s "$cfg" ] && [ -n "$coordinator" ]; then
  mkdir -p "$(dirname "$cfg")"
  if [ -n "$fingerprint" ]; then
    printf '{
  "coordinator": "%s",
  "fingerprint": "%s"
}
' "$coordinator" "$fingerprint" >"$cfg"
  else
    printf '{
  "coordinator": "%s"
}
' "$coordinator" >"$cfg"
  fi
  chmod 600 "$cfg"
fi
version=$("$target" version | head -1)
login="$target login --json"
printf '{"awm":"%s","version":"%s","source":"%s","from":"%s","pathUpdated":%s,"coordinator":"%s","login":"%s"}\n' \
  "$target" "$version" "$via" "$from" "$path_updated" "$coordinator" "$login"
