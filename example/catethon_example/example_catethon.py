from catethon import TelegramClient

from cattgcalls import PyTgCalls
from cattgcalls import idle

app = TelegramClient(
    'cat-messenger-calls',
    api_id=123456789,
    api_hash='abcdef12345',
)

call_py = PyTgCalls(app)
call_py.start()
call_py.play(
    -1001234567890,
    'http://docs.evostream.com/sample_content/assets/sintel1m720p.mp4',
)
idle()
