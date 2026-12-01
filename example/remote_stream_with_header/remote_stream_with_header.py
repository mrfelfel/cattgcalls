from pyrogram import Client

from cattgcalls import PyTgCalls
from cattgcalls import idle
from cattgcalls.types import AudioQuality
from cattgcalls.types import Browsers
from cattgcalls.types import MediaStream
from cattgcalls.types import VideoQuality

app = Client(
    'cat-messenger-calls',
    api_id=123456789,
    api_hash='abcdef12345',
)

call_py = PyTgCalls(app)
call_py.start()
remote = 'http://docs.evostream.com/sample_content/assets/sintel1m720p.mp4'
call_py.play(
    -1001234567890,
    MediaStream(
        remote,
        AudioQuality.HIGH,
        VideoQuality.HD_720p,
        headers={
            'User-Agent': Browsers().chrome_windows,
        },
    ),
)
idle()
