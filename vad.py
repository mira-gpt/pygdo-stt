"""Optional Silero VAD for 8 kHz, mono, signed little-endian PCM."""

from pathlib import Path


def silero_factory(path, threshold=0.5):
    import numpy as np
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = options.inter_op_num_threads = 1
    model = ort.InferenceSession(str(Path(path).expanduser()), options,
                                 providers=['CPUExecutionProvider'])

    def create():
        # Model weights are shared; acoustic history is strictly per call.
        state = np.zeros((2, 1, 128), np.float32)
        context = np.zeros((1, 32), np.float32)
        buffered = bytearray()
        speaking = False

        def detect(frame):
            nonlocal state, context, speaking
            buffered.extend(frame)
            # SIP feeds 20 ms frames; the 8 kHz model takes 32 ms blocks.
            while len(buffered) >= 512:
                pcm = np.frombuffer(bytes(buffered[:512]), '<i2').astype(np.float32).reshape(1, -1)
                del buffered[:512]
                samples = np.concatenate((context, pcm / 32768.0), axis=1)
                score, state = model.run(None, dict(input=samples, state=state,
                                                     sr=np.array(8000, dtype=np.int64)))
                context = samples[:, -32:]
                speaking = score.item() >= threshold
            return speaking

        return detect

    return create
