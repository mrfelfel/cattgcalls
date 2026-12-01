from pyrogram import Client

from cattgcalls import PyTgCalls
from cattgcalls import idle

app = Client(
    'cat-messenger-calls',
    api_id=123456789,
    api_hash='abcdef12345',
)

call_py = PyTgCalls(app)
call_py.start()
call_py.play(
    -1001234567890,
    'test.mkv',
)
idle()
