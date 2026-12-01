---
name: hopenpgp-tools
description: "Use when the user asks to lint or audit an OpenPGP/GPG key for best practices, dump or inspect OpenPGP packets, list keys or find certification paths in a keyring, fetch a key via WKD or HKP, or sign, verify, encrypt or decrypt with a Stateless OpenPGP (SOP) CLI, using hopenpgp-tools (hokey, hot, hkt, hop)."
---

# Pre-requisites

- `hopenpgp-tools` (`brew install hopenpgp-tools`; `apt install hopenpgp-tools`; `pacman -S hopenpgp-tools`).
- `jq` for JSON output (`brew install jq`).
- `gpg` only to export keys from a GnuPG keyring (`brew install gnupg`).

# Restrictions

- Linting, dumping, listing, graphing, fetching and verifying are read-only.
- Export public keys only. Secret keys (`gpg --export-secret-keys`, `hop generate-key`, `hop sign`, `hop decrypt`, `hokey inject-ssh-agent`) need the user's explicit request.
- Write files (exported keyrings, signatures, ciphertext) only to a scratch directory or a path the user approved.

# Basics

Four binaries; run `<binary> <command> --help` for flags.

- `hokey`: one key. `lint` (best-practice audit), `fetch` (HKP/WKD), `canonicalize`, `inject-ssh-agent`.
- `hot`: OpenPGP packets. `dump`, `armor`, `dearmor`, `filter`.
- `hkt`: a whole keyring. `list`, `export-pubkeys`, `findpaths`, `graph` (GraphViz).
- `hop`: SOP CLI (`generate-key`, `extract-cert`, `sign`, `verify`, `encrypt`, `decrypt`, `inline-*`, `revoke-key`, `merge-certs`, ...). Takes armored or binary input.

# Binary input

`hokey`, `hot` and `hkt` read **binary** OpenPGP only; armored input fails with `ParseError {unconsumed = "----BEGIN PGP ..."`. Dearmor first:

```bash
hop dearmor < key.asc | hokey lint
hop dearmor < key.asc > key.pgp
```

GnuPG with keyboxd (`~/.gnupg/public-keys.d`, the default for new GnuPG 2.4+ homes) has no keyring file to point `--keyring` at. Export one into a scratch directory:

```bash
gpg --export > <scratch>/pubring.pgp                    # whole keyring
gpg --export <fingerprint> | hokey lint                 # one key
```

# Output

- Every binary prints a version/licence banner on **stderr**; add `2>/dev/null` when piping stdout.
- `hokey lint` and `hot dump` take `--output-format JSON` (also `YAML`); `hkt list` takes `--output-format JSON`. Prefer JSON and `jq` over parsing the colour-coded pretty output.
- In `hokey lint` JSON, a finding is any `resultColor` of `Red` or `Yellow`. Report every one, with its path, for every key linted:

```bash
hokey lint --output-format JSON < key.pgp 2>/dev/null \
  | jq -c 'paths(objects and (.resultColor=="Red" or .resultColor=="Yellow")) as $p
           | getpath($p) as $r
           | {path: ($p|map(tostring)|join(".")), color: $r.resultColor, findings: $r.resultFindings}'
```

# Keyring targets

`hkt` TARGET is a fingerprint, an 8-octet key ID, or a substring of a UID; `""` matches every key. `hkt findpaths --keyring F "" <from> <to>` searches the whole keyring.

# Fetching keys

`hokey fetch` defaults to `pool.sks-keyservers.net`, which is dead. Use WKD for an email address, or name a live HKP server with an `https://` URL (`hkps://` fails) and a full fingerprint (a short key ID gives `KeySelectionParseError`). Output is armored, so dearmor before `hokey lint`:

```bash
hokey fetch --method WKD user@example.org 2>/dev/null | hop dearmor | hokey lint
hokey fetch --keyserver https://keys.openpgp.org <fingerprint> 2>/dev/null
```

WKD uses only the advanced method (`openpgpkey.<domain>`); a domain serving only the direct method fails with `getAddrInfo ... does not exist`. Fall back to `gpg --locate-keys --auto-key-locate clear,wkd <email>`, then `gpg --export`.
