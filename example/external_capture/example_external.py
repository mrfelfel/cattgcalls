from pyrogram import Client
from pyrogram import filters
from pyrogram.types import Message

from cattgcalls import PyTgCalls
from cattgcalls import filters as fl
from cattgcalls.types import Device
from cattgcalls.types import RecordStream
from cattgcalls.types import StreamFrames
from cattgcalls.types.raw import AudioParameters

app = Client(
    'cat-messenger-calls',
    api_id=123456789,
    api_hash='abcdef12345',
)
call_py = PyTgCalls(app)


@app.on_message(filters.regex('!record'))
async def play_handler(_: Client, message: Message):
    await call_py.record(
        message.chat.id,
        RecordStream(
            audio=True,
            audio_parameters=AudioParameters(
                bitrate=48000,
                channels=2,
            ),
            camera=True,
            screen=True,
        ),
    )


@call_py.on_update(fl.stream_frame())
async def stream_frame_handler(_, update: StreamFrames):
    # Receive all kind of stream frame
    print(update)


@call_py.on_update(
    fl.stream_frame(
        devices=Device.MICROPHONE | Device.SPEAKER,
    ),
)
async def stream_audio_frame_handler(_, update: StreamFrames):
    # Receive only all kind of audio stream frame
    print(update)


call_py.run()
