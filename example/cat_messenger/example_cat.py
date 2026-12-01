"""Play a stream into a Cat Messenger group call.

    python example_cat.py <chat_id> [stream_url]

The first run logs in interactively (phone number, then the code; on the dev
server the code is 12345). `prepare()` dials production by default; set
CATCALLS_HOST / CATCALLS_PORT / CATCALLS_SERVER_KEY to point it at another
deployment -- for dev that is 62.220.127.238:30098 with the published test key
(cat-server's deploy/docker/assets/test-server-rsa.pub).

`calls.play` joins the chat's active voice chat, creating one if none exists;
the logged-in account must be an admin of the megagroup or channel. Joining
needs a reachable SFU/relay: production is host-networked, while the dev
cluster does not publish its UDP ports (cat-server's docs/dev-calls-gap.md), so
on dev the join succeeds and then stays in CONNECTING.
"""

import asyncio
import sys

from cattgcalls import idle
from cattgcalls.cat import prepare

CHAT_ID = int(sys.argv[1]) if len(sys.argv) > 1 else -1001234567890
STREAM = sys.argv[2] if len(sys.argv) > 2 else (
    'http://docs.evostream.com/sample_content/assets/sintel1m720p.mp4'
)


async def main():
    bundle = prepare()
    await bundle.start()
    me = await bundle.client.get_me()
    print(f'connected as {me.id} ({me.first_name})')
    await bundle.calls.play(CHAT_ID, STREAM)
    print(f'joined {CHAT_ID}; press Ctrl+C to leave')
    await idle()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
