const wingAudio = (() => {
  const AudioContextClass = globalThis.AudioContext || globalThis.webkitAudioContext;
  const lookAhead = 0.18;
  const fadeTime = 0.045;
  let context;
  let master;
  let pluckedWave;
  let noise;
  let enabled = false;
  let muted = false;
  let sceneId = -1;
  let scoreBus;
  let cueBus;
  let scoreTimer;
  let suspendTimer;
  let resumeNeeded = false;
  let barIndex;
  let barTime;
  let eventIndex;
  const lastCue = new Map();

  // Each bar holds a bass note and a melody written as [eighth-note offset, MIDI pitch].
  const songs = [
    {
      tempo: 174,
      bars: [
        [50, [[0, 62], [1.5, 65], [3, 67], [4, 69]]],
        [55, [[0, 70], [2, 69], [3, 67], [5, 65]]],
        [48, [[0, 64], [1, 67], [3, 72], [4.5, 70]]],
        [45, [[0, 69], [2, 67], [3.5, 65], [5, 64]]],
        [50, [[0, 62], [2.5, 65], [3, 69], [5, 74]]],
        [58, [[0, 72], [2, 70], [3, 65], [4, 67]]],
        [45, [[0, 69], [2, 67], [3, 64], [4.5, 61]]],
        [50, [[0, 62], [3.5, 69]]],
      ],
    },
    {
      tempo: 188,
      bars: [
        [52, [[0, 64], [1, 65], [2.5, 68], [4, 69]]],
        [53, [[0, 72], [1.5, 74], [3, 72], [5, 69]]],
        [50, [[0, 69], [2, 67], [3, 65], [4.5, 69]]],
        [52, [[0, 68], [1.5, 65], [3, 64]]],
        [57, [[0, 69], [1.5, 72], [3, 76], [4.5, 74]]],
        [53, [[0, 72], [1, 69], [3, 67], [4, 65]]],
        [52, [[0, 68], [2, 69], [3, 68], [4, 65]]],
        [52, [[0, 64], [3, 59], [5, 62]]],
      ],
    },
    {
      tempo: 151,
      bars: [
        [45, [[0, 69], [2, 72], [3.5, 71]]],
        [53, [[0, 69], [2.5, 65], [4, 69]]],
        [50, [[0, 74], [2, 72], [3, 69], [5, 65]]],
        [52, [[0, 68], [2, 71], [3.5, 69]]],
        [45, [[0, 76], [2, 74], [3.5, 72]]],
        [48, [[0, 67], [1.5, 72], [3.5, 71]]],
        [52, [[0, 68], [2, 65], [3, 64], [4.5, 59]]],
        [45, [[0, 57], [3, 64]]],
      ],
    },
  ];

  const pitch = note => 440 * 2 ** ((note - 69) / 12);

  function bus() {
    const gain = context.createGain();
    gain.connect(master);
    return gain;
  }

  function retire(gain) {
    if (!gain) return;
    const now = context.currentTime;
    gain.gain.setTargetAtTime(0, now, 0.008);
    setTimeout(() => gain.disconnect(), fadeTime * 1000);
  }

  function envelope(output, time, volume, attack, duration) {
    const gain = context.createGain();
    gain.gain.setValueAtTime(0, time);
    gain.gain.linearRampToValueAtTime(volume, time + attack);
    gain.gain.exponentialRampToValueAtTime(0.0001, time + duration);
    gain.connect(output);
    return gain;
  }

  function playSource(source, destination, time, length, tail) {
    source.connect(destination);
    source.onended = () => {
      source.disconnect();
      destination.disconnect();
      tail?.disconnect();
    };
    source.start(time);
    source.stop(time + length + 0.01);
  }

  function pluck(output, time, note, volume, length = 0.5) {
    const oscillator = context.createOscillator();
    oscillator.setPeriodicWave(pluckedWave);
    oscillator.frequency.value = pitch(note);
    const filter = context.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(3100, time);
    filter.frequency.exponentialRampToValueAtTime(620, time + length);
    const gain = envelope(output, time, volume, 0.007, length);
    filter.connect(gain);
    playSource(oscillator, filter, time, length, gain);
  }

  function glide(output, time, from, to, volume, length, type = 'sine') {
    const oscillator = context.createOscillator();
    oscillator.type = type;
    oscillator.frequency.setValueAtTime(from, time);
    oscillator.frequency.exponentialRampToValueAtTime(to, time + length * 0.8);
    playSource(oscillator, envelope(output, time, volume, 0.009, length), time, length);
  }

  function brush(output, time, volume, length, center) {
    const source = context.createBufferSource();
    source.buffer = noise;
    source.loop = true;
    const filter = context.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.value = center;
    filter.Q.value = 0.7;
    const gain = envelope(output, time, volume, 0.008, length);
    source.connect(filter);
    filter.connect(gain);
    source.onended = () => {
      source.disconnect();
      filter.disconnect();
      gain.disconnect();
    };
    source.start(time, Math.random() * 0.1);
    source.stop(time + length);
  }

  function chirp(output, time, volume) {
    glide(output, time, 1810, 2950, volume, 0.085);
    glide(output, time + 0.09, 2540, 1970, volume * 0.72, 0.11);
  }

  function arrange(song, area) {
    return song.bars.map(([root, melody], index) => {
      const phrase = melody.map(([beat, note], offset) => ({
        beat,
        play: time => pluck(scoreBus, time, note, offset === 0 ? 0.068 : 0.052,
          area === 2 ? 0.72 : 0.52),
      }));
      phrase.push({ beat: 0, play: time => pluck(scoreBus, time, root, 0.085, 0.95) });
      phrase.push({ beat: 3, play: time => pluck(scoreBus, time, root + 7, 0.046, 0.52) });
      if (index % 2 === 0 || area === 1) {
        phrase.push({ beat: 0, play: time => glide(scoreBus, time, 135, 69, 0.049, 0.19, 'triangle') });
      }
      if (index % 2 === 1 || area === 1) {
        phrase.push({ beat: 3, play: time => brush(scoreBus, time, 0.026, 0.09, 1100) });
      }
      if (area === 1 && index % 2 === 1) {
        phrase.push({ beat: 5, play: time => brush(scoreBus, time, 0.017, 0.065, 2400) });
      }
      if ((area === 0 && index === 7) || (area === 2 && index === 3)) {
        phrase.push({ beat: 4.5, play: time => chirp(scoreBus, time, 0.012) });
      }
      return phrase.sort((a, b) => a.beat - b.beat);
    });
  }

  const scores = songs.map(arrange);

  function schedule() {
    if (!scoreBus || context.state !== 'running') return;
    const now = context.currentTime;
    const eighth = 60 / songs[sceneId].tempo;
    const score = scores[sceneId];
    if (barTime < now - 2) {
      barTime = now + 0.06;
      eventIndex = 0;
    }
    while (barTime < now + lookAhead) {
      const phrase = score[barIndex];
      const event = phrase[eventIndex];
      const time = barTime + event.beat * eighth;
      if (time >= now + lookAhead) return;
      if (time >= now - 0.02) event.play(Math.max(now + 0.004, time));
      eventIndex += 1;
      if (eventIndex === phrase.length) {
        barTime += 6 * eighth;
        barIndex = (barIndex + 1) % score.length;
        eventIndex = 0;
      }
    }
  }

  function stopScore() {
    clearInterval(scoreTimer);
    retire(scoreBus);
    scoreBus = undefined;
  }

  function silence() {
    stopScore();
    retire(cueBus);
    cueBus = undefined;
    lastCue.clear();
  }

  function refresh() {
    if (!context || !enabled || muted || context.state !== 'running') {
      silence();
      return;
    }
    cueBus ||= bus();
    if (sceneId < 0 || scoreBus) return;
    scoreBus = bus();
    barIndex = 0;
    eventIndex = 0;
    barTime = context.currentTime + 0.08;
    schedule();
    scoreTimer = setInterval(schedule, 75);
  }

  function unlock() {
    if (!AudioContextClass) return;
    clearTimeout(suspendTimer);
    enabled = true;
    try {
      if (!context) {
        context = new AudioContextClass();
        master = context.createGain();
        master.gain.value = 0.65;
        master.connect(context.destination);
        pluckedWave = context.createPeriodicWave(new Float32Array(9),
          new Float32Array([0, 1, 0.51, 0.28, 0.19, 0.08, 0.086, 0.04, 0.018]));
        noise = context.createBuffer(1, Math.ceil(context.sampleRate * 0.35), context.sampleRate);
        const samples = noise.getChannelData(0);
        for (let index = 0; index < samples.length; index += 1) {
          samples[index] = Math.random() * 2 - 1;
        }
        context.onstatechange = refresh;
      }
      if (resumeNeeded || context.state !== 'running') {
        resumeNeeded = false;
        context.resume().then(refresh, () => { resumeNeeded = true; });
      }
      refresh();
    } catch {
      enabled = false;
      silence();
    }
  }

  function mute(value) {
    const next = Boolean(value);
    if (muted === next) return;
    muted = next;
    refresh();
  }

  function scene(id) {
    if (!Number.isInteger(id) || id < -1 || id >= scores.length || id === sceneId) return;
    stopScore();
    sceneId = id;
    refresh();
  }

  function suspend() {
    if (!enabled) return;
    enabled = false;
    silence();
    if (context) {
      suspendTimer = setTimeout(() => {
        if (enabled || context.state !== 'running') return;
        resumeNeeded = true;
        context.suspend().catch(() => {});
      }, fadeTime * 1000);
    }
  }

  function flourish(output, now, notes, step, volume) {
    notes.forEach((note, index) => pluck(output, now + step * index, note, volume, 0.44));
  }

  const cues = {
    select: (output, now) => pluck(output, now, 74, 0.085, 0.24),
    takeoff: (output, now) => {
      brush(output, now, 0.067, 0.17, 1000);
      glide(output, now + 0.02, 460, 840, 0.049, 0.18, 'triangle');
    },
    stamp: (output, now, count) => {
      const note = 74 + 2 * (Math.min(3, Math.max(1, count || 1)) - 1);
      flourish(output, now, [note, note + 7], 0.055, 0.089);
    },
    land: (output, now) => {
      pluck(output, now, 57, 0.09, 0.27);
      brush(output, now, 0.035, 0.08, 510);
    },
    gust: (output, now) => brush(output, now, 0.09, 0.39, 480),
    miss: (output, now) => glide(output, now, 339, 176, 0.067, 0.27, 'triangle'),
    deliver: (output, now) => flourish(output, now, [69, 74, 77], 0.085, 0.095),
    page: (output, now) => brush(output, now, 0.084, 0.2, 1550),
    perfect: (output, now) => {
      flourish(output, now, [74, 77, 81, 86], 0.085, 0.086);
      chirp(output, now + 0.35, 0.027);
    },
  };

  function cue(name, n = 0) {
    if (!cueBus || context.state !== 'running' || !Object.hasOwn(cues, name)) return;
    const now = context.currentTime;
    const cooldown = name === 'gust' ? 0.4 : 0.1;
    const count = name === 'stamp' ? Math.min(3, Math.max(1, Math.round(n) || 1)) : 0;
    const key = name === 'stamp' ? `stamp-${count}` : name;
    if (now - (lastCue.get(key) ?? -Infinity) < cooldown) return;
    lastCue.set(key, now);
    cues[name](cueBus, now + 0.01, count);
  }

  return { unlock, mute, scene, cue, suspend };
})();
