class RoomSignalCapture extends AudioWorkletProcessor {
  process(inputs, outputs) {
    const channels = inputs[0];
    if (channels && channels.length && channels[0].length) {
      const samples = new Float32Array(channels[0].length);
      for (const channel of channels) for (let i = 0; i < samples.length; i++) samples[i] += channel[i] / channels.length;
      this.port.postMessage(samples, [samples.buffer]);
    }
    for (const output of outputs) for (const channel of output) channel.fill(0);
    return true;
  }
}
registerProcessor('room-signal-capture', RoomSignalCapture);
