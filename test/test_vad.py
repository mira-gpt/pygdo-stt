import struct
import unittest
from unittest.mock import AsyncMock, Mock

from gdo.sip.daemon.streaming import CallSpeech


class SipVadTest(unittest.IsolatedAsyncioTestCase):
    async def test_vad_can_open_a_turn_on_quiet_frames_and_keep_preroll(self):
        begin = struct.pack('<h', 20) * 160
        voice = struct.pack('<h', 35) * 160
        quiet = bytes(320)
        vad = Mock(side_effect=[False, True, True, True] + [False] * CallSpeech.PAUSE)
        backend = Mock(transcribe=AsyncMock(return_value='quiet words'))
        speech = CallSpeech(backend, vad=vad)
        for frame in [begin, voice, voice, voice] + [quiet] * CallSpeech.PAUSE:
            speech.feed(frame)
        await speech.task
        self.assertEqual('TEXT ' + b'quiet words'.hex(), speech.next())
        data = backend.transcribe.await_args.args[0].data
        self.assertEqual(4 * 640, len(data))
        self.assertEqual(begin[:2], data[:2])

    async def test_detector_failure_uses_level_for_the_current_frame(self):
        mark = Mock()
        vad = Mock(side_effect=RuntimeError('test detector error'))
        speech = CallSpeech(None, mark, vad=vad)
        loud = struct.pack('<h', 2000) * 160
        speech.feed(loud)
        speech.feed(loud)
        self.assertEqual(2, speech.voice_frames)
        vad.assert_called_once()
        mark.assert_called_once_with('vad.failed_using_level')
