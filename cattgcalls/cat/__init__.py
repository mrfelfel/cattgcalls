"""Cat Messenger wiring for cattgcalls.

cattgcalls is PyTgCalls with the import root renamed. This package is the only
Cat Messenger-specific part of the tree: `prepare()` builds a `catethon`
client against the Cat Messenger MTProto edge and binds a `PyTgCalls` to it.

Nothing here re-states a wire format. Call transport parameters (SFU
candidates, TURN credentials, the negotiated phone protocol) come from the
server in `updateGroupCallConnection` and `phoneCall.connections`; the media
engine is ntgcalls. The three things a client must know before connecting --
host, DC and the server's RSA key -- are owned by `catethon.cat.server` and
only re-read here.

Upstream modules never import this package, so a rebase onto a new PyTgCalls
release only touches the mechanical rename.
"""

from .calls import CatCalls
from .calls import prepare
from .calls import register_server_key
from .config import DEFAULT_SESSION_FILE
from .config import CatCallsSettings
from .config import from_env

__all__ = [
    'CatCalls',
    'CatCallsSettings',
    'DEFAULT_SESSION_FILE',
    'from_env',
    'prepare',
    'register_server_key',
]
