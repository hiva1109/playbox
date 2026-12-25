"use strict";
/* 놀이 상자 효과음. 외부 파일 없이 WebAudio 로 만든다.
   쓰는 법: SFX.play(ctx, destination, name, opt)
   ctx 는 이미 깨어 있는 AudioContext, destination 은 연결할 노드. 여기서 ctx 를 만들거나 깨우지 않는다. */
// 같은 출력에 소리가 몰려도 먼저 울린 음의 꼬리를 자르지 않는다.
const sfxEnds = new WeakMap();
const SFX = {
  names: ['tap','pop','good','miss','step','bump','flip','whoosh','sticker','win','peek','note'],
  play(ctx, destination, name, opt) {
    if (!SFX.names.includes(name)) return;
    const now = ctx.currentTime;
    const i = Number.isInteger(opt?.i) && opt.i >= 0 ? opt.i : 0;

    // 세 소리까지 제 크기로, 이후 1/2, 1/5, 1/10… 로 줄여 합산 크기를 제한한다.
    let ends = sfxEnds.get(destination);
    if (!ends) {
      ends = [];
      sfxEnds.set(destination, ends);
    }
    let slot = 0;
    while (ends[slot] > now) slot++;
    const level = 1 / (1 + Math.max(0, slot - 2) ** 2);
    ends[slot] = now;

    // 시간은 초 단위. 시작과 끝을 모두 0으로 만들어 짧은 음도 튀지 않게 한다.
    function ring(source, at, length, peak, attack, filter) {
      const start = now + at;
      const end = start + length;
      const top = start + Math.min(attack, length * 0.45);
      const envelope = ctx.createGain();
      const gain = envelope.gain;
      gain.setValueAtTime(0, start);
      gain.linearRampToValueAtTime(peak * level, top);
      gain.exponentialRampToValueAtTime(peak * level * 0.015, start + length * 0.9);
      gain.linearRampToValueAtTime(0, end);

      if (filter) source.connect(filter);
      (filter || source).connect(envelope);
      envelope.connect(destination);
      source.onended = () => {
        source.disconnect();
        if (filter) filter.disconnect();
        envelope.disconnect();
      };
      source.start(start);
      source.stop(end);
      ends[slot] = Math.max(ends[slot], end);
    }

    function tone(at, hz, length, peak, attack, to = hz, dip) {
      const osc = ctx.createOscillator();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(hz, now + at);
      if (dip) osc.frequency.exponentialRampToValueAtTime(dip, now + at + length * 0.28);
      if (to !== hz) osc.frequency.exponentialRampToValueAtTime(to, now + at + length * 0.7);
      ring(osc, at, length, peak, attack);
    }

    // 나무 건반의 짧은 울림을 겹친다. 높은 성분이 먼저 사라진다.
    function chime(at, hz, length, peak) {
      tone(at, hz, length, peak, 0.008);
      tone(at, hz * 2.01, length * 0.48, peak * 0.24, 0.005);
      if (hz < 750) tone(at, hz * 3.18, length * 0.23, peak * 0.1, 0.004);
    }

    // 종이와 바람 소리는 짧은 잡음에서 움직이는 주파수 대역만 남긴다.
    function air(length, from, to, peak) {
      const buffer = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * length), ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let j = 0; j < data.length; j++) data[j] = Math.random() * 2 - 1;
      const noise = ctx.createBufferSource();
      noise.buffer = buffer;
      const band = ctx.createBiquadFilter();
      band.type = 'bandpass';
      band.Q.value = 1.2;
      band.frequency.setValueAtTime(from, now);
      band.frequency.exponentialRampToValueAtTime(to, now + length * 0.8);
      ring(noise, 0, length, peak, length * 0.36, band);
    }

    switch (name) {
      case 'tap':
        chime(0, 698.46, 0.08, 0.072);
        break;
      case 'pop':
        tone(0, 440, 0.135, 0.137, 0.012, 1140);
        tone(0, 880, 0.065, 0.032, 0.008, 1510);
        break;
      case 'good':
        chime(0, 523.25, 0.22, 0.116);
        chime(0.115, 659.25, 0.23, 0.112);
        chime(0.23, 783.99, 0.31, 0.108);
        break;
      case 'miss':
        // 부드럽게 내려앉았다가 질문하듯 끝을 살짝 올린다.
        tone(0, 466.16, 0.45, 0.104, 0.065, 523.25, 415.3);
        tone(0, 932.32, 0.45, 0.02, 0.065, 1046.5, 830.6);
        break;
      case 'step':
        chime(0, [392, 440, 493.88, 587.33, 659.25][i % 5], 0.088, 0.058);
        break;
      case 'bump':
        tone(0, 493.88, 0.21, 0.127, 0.02, 329.63);
        tone(0, 987.76, 0.13, 0.038, 0.016, 659.26);
        break;
      case 'flip':
        air(0.18, 1450, 620, 0.125);
        tone(0, 740, 0.09, 0.11, 0.009, 555);
        chime(0.105, 493.88, 0.125, 0.096);
        break;
      case 'whoosh':
        air(0.4, 520, 1750, 0.145);
        tone(0, 350, 0.37, 0.08, 0.125, 890);
        break;
      case 'sticker':
        chime(0, 783.99, 0.26, 0.102);
        chime(0.09, 1046.5, 0.28, 0.093);
        chime(0.17, 1318.51, 0.21, 0.078);
        chime(0.245, 1174.66, 0.325, 0.083);
        break;
      case 'win':
        chime(0, 523.25, 0.31, 0.112);
        chime(0.16, 783.99, 0.29, 0.1);
        chime(0.32, 659.25, 0.35, 0.107);
        chime(0.56, 880, 0.29, 0.098);
        chime(0.72, 783.99, 0.27, 0.096);
        chime(0.91, 523.25, 0.51, 0.066);
        chime(0.91, 1046.5, 0.47, 0.075);
        break;
      case 'peek':
        tone(0, 392, 0.17, 0.085, 0.03, 523.25);   // 커튼이 열리는 순간에 맞춰 앞당김
        chime(0.1, 659.25, 0.35, 0.105);
        chime(0.16, 987.77, 0.43, 0.1);
        break;
      case 'note': {
        const ms = Number.isFinite(opt?.ms) && opt.ms > 0 ? opt.ms : 400;
        chime(0, [523.25, 659.25, 783.99, 1046.5][i % 4], ms / 1000, 0.119);
        break;
      }
    }
  }
};
if (typeof module !== 'undefined') module.exports = SFX;
