# cattgcalls — Cat Messenger calls

`cattgcalls` is [PyTgCalls](https://github.com/pytgcalls/pytgcalls) for
[Cat Messenger](https://catroom.ir). The library is upstream's, unmodified
apart from a mechanical import rename, plus a small `cattgcalls/cat/` layer
that connects it through [catethon](https://github.com/mrfelfel/catethon),
the Cat Messenger Telethon fork. Licensing is unchanged: LGPL-3.0-or-later;
see `FORK.md` and `NOTICE`.

```python
import asyncio
from cattgcalls import idle
from cattgcalls.cat import prepare

async def main():
    bundle = prepare()            # catethon client + PyTgCalls, from the env
    await bundle.start()          # connects; logs in on first run
    await bundle.calls.play(-1001234567890, 'https://example.com/stream.mp4')
    await idle()

asyncio.run(main())
```

`prepare()` reads the same environment as the other Cat Messenger Python tools
(`SESSION`, `SOCKS5_PROXY`, `TELEGRAM_PROXY_URL`, `CATETHON_*`, plus
`CATCALLS_*` overrides) and dials the Cat Messenger MTProto edge; call
transport (SFU candidates, TURN credentials) comes from the server in
`updateGroupCallConnection` / `phoneCall.connections`, so nothing media-side is
configured here. Call joining needs a reachable SFU/TURN; see
`docs/dev-calls-gap.md` in cat-server for what the dev cluster cannot serve yet.

The rest of this README is upstream's, kept so the API documented there still
applies.

---

<img src="https://raw.githubusercontent.com/pytgcalls/pytgcalls/master/.github/images/banner.png" alt="pytgcalls logo" />
<p align="center">
    <b>A simple and elegant client that allows you to make group voice calls quickly and easily.</b>
    <br>
    <a href="https://github.com/pytgcalls/pytgcalls/tree/master/example">
        Examples
    </a>
    •
    <a href="https://pytgcalls.github.io/">
        Documentation
    </a>
    •
    <a href="https://pypi.org/project/py-tgcalls/">
        PyPi
    </a>
    •
    <a href="https://t.me/pytgcallsnews">
        Channel
    </a>
    •
    <a href="https://t.me/pytgcallschat">
        Chat
    </a>
</p>

# PyTgCalls [![PyPI](https://img.shields.io/pypi/v/py-tgcalls.svg?logo=python&logoColor=%23959DA5&label=pypi&labelColor=%23282f37)](https://pypi.org/project/py-tgcalls/) [![Downloads](https://img.shields.io/pepy/dt/py-tgcalls?logoColor=%23959DA5&labelColor=%23282f37&color=%2328A745)](https://pepy.tech/project/py-tgcalls)
This project allows making Telegram call using MtProto and WebRTC, this is possible thanks to the power of [NTgCalls] library and [@evgeny-nadymov]

#### Example Usage
```python
from cattgcalls import PyTgCalls
from cattgcalls import idle

...
chat_id = -1001185324811
app = PyTgCalls(client)
app.start()
app.play(
    chat_id,
    'http://docs.evostream.com/sample_content/assets/sintel1m720p.mp4',
)
idle()
```

## Features
- Prebuilt wheels for macOS, Linux and Windows.
- A Cat Messenger `catethon` client (upstream `Telethon` is not wired in this fork; Pyrogram support is upstream code, unused here).
- Work with voice chats in channels and chats.
- Join as channels or chats.
- Mute/unmute, pause/resume, stop/play, volume control and more...

## Requirements
- Python 3.10 or higher.
- An MTProto Client
- A [Telegram API key](https://docs.pyrogram.org/intro/setup#api-keys).

## How to install?
Here's how to install the PyTgCalls lib, the commands are given below:

``` bash
# With Git
pip install git+https://github.com/mrfelfel/cattgcalls -U

pip install cattgcalls -U
```

## Key Contributors
* <b><a href="https://github.com/Laky-64">@Laky-64</a> (DevOps Engineer, Software Architect):</b>
    * Played a crucial role in developing PyTgCalls being an ex developer of pyservercall and of tgcallsjs.
    * Automation with GitHub Actions
* <b><a href="https://github.com/kuogi">@kuogi</a> (Senior UI/UX designer, Documenter):</b>
    * As a Senior UI/UX Designer, Kuogi has significantly improved the user interface of our documentation,
      making it more visually appealing and user-friendly.
    * Played a key role in writing and structuring our documentation, ensuring that it is clear,
      informative, and accessible to all users.
* <b><a href="https://github.com/vrumger">@vrumger</a> (Senior Node.js Developer, Software Architect):</b>
    * Has made important fixes and enhancements to the WebRTC component of the library,
      improving its stability and performance.
    * Main developer of TgCallsJS
* <b><a href="https://github.com/alemidev">@alemidev</a> (Senior Python Developer):</b>
    * Has made important fixes and enhancements to the async part of the library

## Junior Developers
* <b><a href="https://github.com/TuriOG">@TuriOG</a> (Junior Python Developer):</b>
    * Currently working on integrating NTgCalls into <a href="//github.com/pytgcalls/pytgcalls">PyTgCalls</a>, an important step
      in expanding the functionality and usability of the library.

## Special Thanks
* <b><a href="https://github.com/evgeny-nadymov">@evgeny-nadymov</a>:</b>
  A heartfelt thank you to Evgeny Nadymov for graciously allowing us to use their code from telegram-react.
  His contribution has been pivotal to the success of this project.

[NTgCalls]: https://github.com/pytgcalls/ntgcalls
[@evgeny-nadymov]: https://github.com/evgeny-nadymov/
