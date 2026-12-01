"""Bind PyTgCalls to a Cat Messenger catethon client.

`prepare()` is the one entry point a Cat Messenger user needs. It reuses
`catethon.cat.server.prepare`, which owns the host/DC/server-key defaults and
installs the RSA-PAD key-exchange patch this server requires; nothing about
that handshake is repeated here.

What is specific to calls is the binding: upstream PyTgCalls only accepts a
client whose package name it recognises. The fork's adapter recognises
`catethon` (see `cattgcalls/mtproto/mtproto_client.py`), so a catethon client
passed straight to `PyTgCalls(client)` works too -- `prepare()` just spares the
user from assembling the two correctly and from picking a session file that
collides with a fetcher's.
"""

import pathlib

from catethon.cat import prepare as _prepare_catethon
from catethon.cat.proxy import parse_proxy
from catethon.cat.server import register_server_key as _register_catethon_key

from ..cattgcalls import PyTgCalls
from .config import CatCallsSettings
from .config import from_env


class CatCalls:
    """A catethon client and the PyTgCalls instance bound to it."""

    def __init__(
        self,
        client,
        calls,
        settings,
    ):
        self.client = client
        self.calls = calls
        self.settings = settings

    async def start(self):
        """Connect (logging in if needed) and start dispatching updates.

        `PyTgCalls.start()` starts the underlying Telethon-style client when it
        is not connected, so this is the only await a caller needs.
        """
        await self.calls.start()
        return self


def register_server_key(path=None):
    """Register the Cat Messenger key, plus `path` if a deployment needs it.

    The packaged production key comes from catethon. `path` is for dev/private
    deployments that generate their own identity: their *public* key is
    registered the same way Telethon registers Telegram's. Nothing secret is
    read here or stored in this package.
    """
    _register_catethon_key()
    if path:
        from catethon.crypto import rsa

        rsa.add_key(pathlib.Path(path).read_text(encoding='utf-8'), old=False)


def prepare(
    session=None,
    *,
    settings=None,
    transport='tcp',
    workers=None,
    server_key=None,
    **client_kwargs,
):
    """Build a Cat Messenger client and its PyTgCalls, not yet connected.

    `session` is anything `catethon.TelegramClient` accepts; when omitted the
    calls session file from settings is used. Returned `CatCalls` exposes
    `.client` (catethon) and `.calls` (PyTgCalls).
    """
    settings = settings or from_env()
    register_server_key(
        server_key if server_key is not None else settings.server_key,
    )

    extra = dict(client_kwargs)
    proxy = parse_proxy(settings.proxy)
    if proxy is not None:
        extra.setdefault('proxy', proxy)

    ready = _prepare_catethon(
        session or settings.session,
        host=settings.host,
        port=settings.port,
        dc_id=settings.dc_id,
        transport=transport,
        **extra,
    )
    client = ready.make_client(settings.api_id, settings.api_hash)
    calls = PyTgCalls(
        client,
        workers=workers or settings.workers or PyTgCalls.WORKERS,
    )
    return CatCalls(client, calls, settings)
