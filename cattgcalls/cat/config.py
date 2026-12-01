"""Settings for a Cat Messenger calls client.

The client identity -- api_id/api_hash, proxy, device strings -- is not
redefined here. `catethon.cat.config` already owns that contract and reads the
names cat-server's Go tools use (`SESSION`, `SOCKS5_PROXY`,
`TELEGRAM_PROXY_URL`); duplicating them would let a calls bot describe a
different client than the fetchers. This module adds only what is specific to
calls:

- which session file the calls tool owns (a bot must not overwrite a human's
  fetcher session),
- the worker count passed to `PyTgCalls`,
- connection overrides for non-production deployments.

Precedence for every value: a `CATCALLS_*` variable, then the name the other
cat-server tools use, then catethon's default. Production needs no variables at
all; `CATCALLS_HOST`/`CATCALLS_PORT`/`CATCALLS_SERVER_KEY` exist so a dev
deployment can be reached without editing code.
"""

import os
from dataclasses import dataclass
from typing import Optional

from catethon.cat.config import CatClientSettings
from catethon.cat.config import from_env as _catethon_from_env
from catethon.cat.server import DEFAULT_DC_ID
from catethon.cat.server import DEFAULT_HOST
from catethon.cat.server import DEFAULT_PORT

# Distinct from catethon's `cat-messenger.session`: a calls bot logging in as
# the same account as a fetcher would otherwise re-use (or clobber) its file.
DEFAULT_SESSION_FILE = 'cat-messenger-calls.session'


def _first(env, names, default=None):
    for name in names:
        value = (env.get(name) or '').strip()
        if value:
            return value
    return default


def _int_or_none(value):
    if value is None or value == '':
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValueError('%r is not an integer' % (value,))


@dataclass(frozen=True)
class CatCallsSettings:
    """A resolved calls client: catethon's settings plus the call extras."""

    client: CatClientSettings
    session: str = DEFAULT_SESSION_FILE
    workers: Optional[int] = None
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    dc_id: int = DEFAULT_DC_ID
    server_key: Optional[str] = None

    @property
    def api_id(self):
        return self.client.api_id

    @property
    def api_hash(self):
        return self.client.api_hash

    @property
    def proxy(self):
        return self.client.proxy_url


def from_env(environ=None):
    """Read CatCallsSettings from the environment."""
    env = os.environ if environ is None else environ
    base = _catethon_from_env(env)
    session = _first(env, ('CATCALLS_SESSION', 'SESSION'), DEFAULT_SESSION_FILE)
    return CatCallsSettings(
        client=base,
        session=session,
        workers=_int_or_none(_first(env, ('CATCALLS_WORKERS',))),
        host=_first(env, ('CATCALLS_HOST',), DEFAULT_HOST),
        port=_int_or_none(_first(env, ('CATCALLS_PORT',))) or DEFAULT_PORT,
        dc_id=_int_or_none(_first(env, ('CATCALLS_DC_ID',))) or DEFAULT_DC_ID,
        server_key=_first(env, ('CATCALLS_SERVER_KEY',)),
    )
