# PyGDO STT

Optional local speech recognition. Audio's existing Qwen model worker still
does the inference. The STT supervisor exposes the same audio protocol on a
private Unix socket and adds a read-only status request. It accepts one job
at a time with no server-side queue; it never stores audio or text in logs.

Install the `stt` module to enable the owner-only `stt.status` command.
It reports each instance as loading, ready, busy, failed or unavailable,
and shows the last successful inference time (UTC, since the current start).

## Supervised worker

The supplied `systemd/pygdo-stt@.service` is an opt-in **user** unit. Install
it in the user service directory and create
`~/.config/pygdo/stt-shared.env` or `stt-sip.env` for the intended instance:

```ini
PYTHONPATH=/path/to/pygdo
PYGDO_STT_PYTHON=/path/to/qwen-environment/bin/python
MIRA_QWEN_ASR_MODEL=/path/to/local/model
```

The chosen environment must already support the existing Qwen worker. The
service uses a systemd-owned private runtime directory and restarts if the
worker exits or stalls. Start `pygdo-stt@sip.service` in the user manager
once configured, then run `stt.status`. After verifying readiness, point the
SIP helper's `MIRA_SIP_QWEN_SOCKET` at
`$XDG_RUNTIME_DIR/pygdo-stt-sip/stt.sock`. A separate shared instance is
available for a future migration; do not change existing mic or film
settings for the SIP trial.

## Optional Silero trial

Set `MIRA_SIP_SILERO_MODEL` in the SIP helper environment to a local
Silero VAD ONNX file supporting 8 kHz, and install NumPy and ONNX Runtime
in the SIP helper's environment. No model is downloaded at runtime. With
the variable unset, or if the detector fails to load or run, SIP uses its
existing level detector. The detector flags speech, not speaker identity.

[Silero VAD](https://github.com/snakers4/silero-vad/blob/master/LICENSE)
is an optional external MIT-licensed dependency. No model files are bundled.
