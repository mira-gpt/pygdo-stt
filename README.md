# PyGDO STT

Optional diagnostics and VAD for Audio's Fast and Slow transcription
services. Install the `stt` module to enable the owner-only `stt.status`
command. It reports both Audio services' status and their last successful
inference time (UTC, since the current start). See the Audio module README
for service installation; this module does not run a third service.

## Optional Silero trial

Set `MIRA_SIP_SILERO_MODEL` in the SIP helper environment to a local
Silero VAD ONNX file supporting 8 kHz, and install NumPy and ONNX Runtime
in the SIP helper's environment. No model is downloaded at runtime. With
the variable unset, or if the detector fails to load or run, SIP uses its
existing level detector. The detector flags speech, not speaker identity.

[Silero VAD](https://github.com/snakers4/silero-vad/blob/master/LICENSE)
is an optional external MIT-licensed dependency. No model files are bundled.
