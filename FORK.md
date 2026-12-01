# Fork notes — cattgcalls

`cattgcalls` is a fork of [PyTgCalls](https://github.com/pytgcalls/pytgcalls)
made for [Cat Messenger](https://catroom.ir). Read this together with
`UPSTREAM_SYNC.md` (how a rebase works) and `NOTICE` (licence provenance).

| | value |
|---|---|
| upstream | PyTgCalls 3.0.1, `pytgcalls/pytgcalls@d3a9e2da`, 2026-11-24 |
| upstream licence | LGPL-3.0-or-later (`LICENSE`, unchanged) |
| fork | <https://github.com/mrfelfel/cattgcalls>, branch `cattgcalls/main` |
| import package | `cattgcalls` |
| version string | `3.0.1.2` = upstream 3.0.1 + fork revision 2 |
| client library | [catethon](https://github.com/mrfelfel/catethon) (Telethon fork, required dependency) |
| PyPI | `cattgcalls` 3.0.1.2 (live, Trusted Publishing) |
| cat-server doc | `docs/cattgcalls.md` |

## Why fork

PyTgCalls is the client half of the call stack Cat Messenger already
implements on the server: `internal/sfu` is the pion SFU that speaks the
tgcalls group-call JSON, `internal/turnsrv` issues TURN REST credentials, and
`internal/rpc/phone_*` implements `phone.requestCall` … `phone.joinGroupCall`
including conferences and chain blocks. The media engine, ntgcalls, already
produces exactly the join payload that server parses and consumes exactly the
`updateGroupCallConnection` transport it emits.

What PyTgCalls cannot give us from PyPI is the *client*: it only accepts a
Pyrogram or Telethon client, and stock Telethon cannot complete a handshake
with this server (the RSA-PAD key exchange). The fork is small because the
missing piece is small: teach PyTgCalls to accept `catethon`, which is the
Telethon fork that already speaks Cat Messenger's handshake. A wrapper module
could not do that from outside — the client-type check lives inside the
package.

## What changed

| | before | after |
|---|---|---|
| import root | `pytgcalls` | `cattgcalls` |
| distribution | `py-tgcalls` | `cattgcalls` |
| Telethon-dialect adapter | `mtproto/telethon_client.py`, imports `telethon` | `mtproto/catethon_client.py`, imports `catethon` |
| client detection | `package_name == 'telethon'` | `package_name == 'catethon'` |
| environment check | `telethon.__version__ >= 1.24.0` | `catethon.__version__ >= 1.46.1` |
| update check | reads `pytgcalls/pytgcalls` on GitHub | reads `mrfelfel/cattgcalls` |
| Cat Messenger wiring | — | `cattgcalls/cat/` |
| logging | logger `pytgcalls` | logger `cattgcalls` |
| release workflow | upstream's `build-and-publish-wheels.yml` (manual, publishes `py-tgcalls`) | `publish.yml` (tag-triggered, Trusted Publishing for `cattgcalls`) |

The rename is mechanical: `from pytgcalls …` → `from cattgcalls …`, two files
renamed, one URL, twelve logger names. The generated/engine part of the
library is untouched.

## The `cat/` layer

- `cattgcalls.cat.prepare()` builds a `catethon` client with catethon's own
  server defaults and RSA-PAD patch, then binds `PyTgCalls` to it.
- `CatCalls` bundles `.client` (catethon) and `.calls` (PyTgCalls); `.start()`
  connects and starts update dispatch.
- `from_env()` reads the same environment as the other Cat Messenger Python
  tools (`SESSION`, `SOCKS5_PROXY`, `TELEGRAM_PROXY_URL`, `CATETHON_*`) plus
  `CATCALLS_*` for the calls session and non-production endpoints.
- No call-transport parameter is configured here. SFU candidates come from
  `updateGroupCallConnection`; TURN credentials come from
  `phoneCall.connections`; the phone protocol is ntgcalls' own.

Nothing in `cat/` is imported by upstream modules, so a rebase never merges
our code.

## What is deliberately not changed

- **Class and module API names.** `PyTgCalls`, `MediaDevices`, `idle` and the
  rest keep upstream names: the upstream documentation applies unchanged.
- **Pyrogram support.** The adapter stays as upstream wrote it. It is unused
  against Cat Messenger (there is no Pyrogram fork with this handshake); the
  lazy import means it costs nothing when absent.
- **The TL layer.** It lives in ntgcalls, a dependency, not in this package.
- **Prose and URLs.** Upstream documentation links stay, because they resolve
  and the API is unchanged.

## What is deliberately not supported

- **Stock `telethon`.** A plain Telethon client is rejected with
  `InvalidMTProtoClient`; use `catethon`. This is the one upstream feature the
  fork removes, and it is the point of the fork. `py-tgcalls` remains
  installable beside it for Telegram's cloud.
- **Telegram's own cloud.** A catethon client can be pointed at Telegram (the
  bundled api pair is public), but nothing here is tested against it.
- **Call recording, RTMP livestream serving, and the conference broadcast
  path against Cat Messenger.** The library code exists upstream; cat-server
  implements conferences and RTMP group calls, but no end-to-end test has been
  run. Treat them as unverified until cat-server's own docs say otherwise.

## Licence

Upstream is LGPL-3.0-or-later. The fork does not relicense anything:

- `LICENSE` is upstream's file, byte for byte.
- Every modified file keeps its copyright header; the startup banner keeps the
  original author notice and adds only the fork identification.
- The fork is distributed as source at the URL above, and wheels contain the
  `.py` files.
- `cattgcalls/cat/` is new code in the same distribution and is offered under
  the same LGPL-3.0-or-later so the package has a single licence and adds no
  restrictions of its own.
- Modifications and their date are recorded in `NOTICE` and in git history.
