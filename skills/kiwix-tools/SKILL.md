---
name: kiwix-tools
description: "Use when the user asks to find or download ZIM files (offline Wikipedia, Stack Exchange, Gutenberg, ...), search or read articles in a ZIM file, serve ZIM files over HTTP, or manage a Kiwix library XML, using kiwix-tools (kiwix-serve, kiwix-manage, kiwix-search)."
---

# Pre-requisites

- `kiwix-tools` 3.8+ (`apt install kiwix-tools`; `pacman -S kiwix-tools`). Homebrew has no formula: on macOS unpack `https://download.kiwix.org/release/kiwix-tools/kiwix-tools_macos-arm64-<version>.tar.gz` onto `PATH`. Docker: `ghcr.io/kiwix/kiwix-serve`.
- `curl` and `jq` for the HTTP API and the online catalog.

# Restrictions

- Searching, reading and `kiwix-manage ... show` are read-only.
- Download a ZIM file only after the user approves the file and its size (`length` in the catalog). Full Wikipedia is over 100 GB.
- `kiwix-manage add|remove` writes the library XML; run it on a library the user named or one in a scratch directory.
- Start `kiwix-serve` on `127.0.0.1` with an unprivileged port, and stop it when done. Listen on other addresses only when the user asks to share it on a network.

# Basics

Run `<tool> --help` for every flag.

- `kiwix-search ZIM PATTERN`: full-text search; prints matching titles only, one per line. `-s` suggests titles from a prefix. Needs a ZIM tagged `_ftindex:yes`.
- `kiwix-manage LIB.xml add|remove|show`: maintains the library XML that lists ZIM files. `show` prints each book's `id`, `name`, `path`, `tags` and `articleCount`. Its `size` field says KB but is in bytes.
- `kiwix-serve`: serves ZIM files (`kiwix-serve [opts] a.zim b.zim`) or a library (`--library LIB.xml`, add `-M` to reload when it changes). The default port is 80, so always pass `-p`.

# Finding and downloading ZIM files

The online catalog is OPDS (Atom XML):

```bash
curl -sSL 'https://library.kiwix.org/catalog/v2/entries?q=<words>&lang=eng&count=20'
```

Each `<entry>` has `<name>` (e.g. `wikipedia_en_ray-charles`), `<flavour>` (`maxi` with pictures, `nopic`, `mini` with introductions only), `<tags>` and an acquisition link such as `href="https://lb.download.kiwix.org/zim/wikipedia/<file>.zim.meta4" length="<bytes>"`. Drop `.meta4` and download from `https://download.kiwix.org/zim/<category>/<file>.zim` with `curl -fSL -o`.

# Reading articles through kiwix-serve

`kiwix-search` gives titles but no paths. To read an article, serve the file and use the HTTP API:

```bash
kiwix-serve -i 127.0.0.1 -p 8199 /path/to/file.zim &   # note the PID; kill it when done
```

- **Book name**: the ZIM file name without `.zim` (`wikipedia_en_ray-charles_mini_2026-10.zim` → `wikipedia_en_ray-charles_mini_2026-10`). The `<name>` in the catalog is not the URL name. List the names from `/catalog/v2/entries` (`href="/content/<book>"`).
- **Full-text search**: `/search?books.name=<book>&pattern=<words>&format=xml&pageLength=10` returns RSS. Each `<item>` has `<title>`, `<link>/content/<book>/<path></link>`, a snippet and `<opensearch:totalResults>`. Leave out `books.name` to search every book.
- **Title suggestions**: `/suggest?content=<book>&term=<prefix>&count=10` returns JSON with a `path` per hit.
- **Article**: `/raw/<book>/content/<path>` returns the article's HTML without the Kiwix toolbar; convert it to text before quoting (e.g. `pandoc -f html -t plain`). `/content/<book>/<path>` is the browser view, and `/content/<book>` redirects to the main page.
- **Random article**: `/random?content=<book>` redirects (302) to one.
