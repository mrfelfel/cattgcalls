from pyrogram import Client

from cattgcalls import MediaDevices
from cattgcalls import PyTgCalls
from cattgcalls import idle
from cattgcalls.types import MediaStream

app = Client(
    'cat-messenger-calls',
    api_id=123456789,
    api_hash='abcdef12345',
)

call_py = PyTgCalls(app)
call_py.start()
call_py.play(
    -1001234567890,
    MediaStream(
        MediaDevices.screen_devices()[0],
        audio_path=MediaDevices.microphone_devices()[0],
    ),
)
idle()
