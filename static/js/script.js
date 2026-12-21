/* ==========================================================================
   The Proposal — Interactive Client Logic
   Zero globals, zero inline styles, reduced-motion aware, no tracking.
   ========================================================================== */

(() => {
  'use strict';

  const REDUCED_MOTION_QUERY = window.matchMedia('(prefers-reduced-motion: reduce)');
  const REVEAL_INTERVAL_MS = 1100;
  const LOVE_NOTE_DELAY_MS = 450;
  const CELEBRATION_COOLDOWN_MS = 2600;
  const MAX_ACTIVE_HEARTS = 28;
  const BURST_HEART_COUNT = 18;
  const HEART_LIFETIME_MS = 4600;
  const HEART_GLYPHS = ['❤', '♥', '♡', '💕'];
  const HEART_SIZES = ['sm', 'md', 'lg'];
  const HEART_TONES = ['1', '2', '3', '4'];

  const prefersReducedMotion = () => REDUCED_MOTION_QUERY.matches;

  /* ----------------------------------------------------------------------
   * Optional Background Music Controller (no autoplay, manual controls)
   * Uses static/audio/<MUSIC_FILENAME> when configured; otherwise plays a
   * gentle, soft Web Audio music-box progression on user gesture.
   * ---------------------------------------------------------------------- */
  const initAudioControl = () => {
    const container = document.getElementById('audio-control');
    const toggleBtn = document.getElementById('btn-music-toggle');
    const toggleLabel = document.getElementById('music-toggle-label');
    const muteBtn = document.getElementById('btn-music-mute');
    const muteIcon = document.getElementById('music-mute-icon');
    const audioEl = document.getElementById('bg-audio');

    if (!container || !toggleBtn || !toggleLabel || !muteBtn || !muteIcon) {
      return;
    }

    const musicLabel = container.dataset.musicLabel || 'gentle melody';
    const hasAudioFile = Boolean(container.dataset.musicUrl && audioEl);

    let isPlaying = false;
    let isMuted = false;

    // Web Audio fallback state (soft music-box arpeggio)
    let audioCtx = null;
    let masterGain = null;
    let melodyTimer = null;
    let stepIndex = 0;

    // Warm romantic chords: Cmaj7 -> Am7 -> Fmaj7 -> Gmaj7 (Hz)
    const melodyNotes = [
      261.63, 329.63, 392.00, 493.88,
      220.00, 261.63, 329.63, 392.00,
      174.61, 220.00, 261.63, 329.63,
      196.00, 246.94, 293.66, 392.00,
    ];

    const syncButtons = () => {
      toggleBtn.setAttribute('aria-pressed', String(isPlaying));
      toggleBtn.setAttribute(
        'aria-label',
        isPlaying ? `Pause ${musicLabel}` : `Play ${musicLabel}`
      );
      toggleLabel.textContent = isPlaying ? 'Pause music' : 'Play music';

      muteBtn.hidden = !isPlaying;
      muteBtn.setAttribute('aria-pressed', String(isMuted));
      muteBtn.setAttribute('aria-label', isMuted ? 'Unmute music' : 'Mute music');
      muteIcon.textContent = isMuted ? '🔇' : '🔊';
    };

    const scheduleSynthNote = () => {
      if (!audioCtx || !masterGain || !isPlaying) {
        return;
      }
      const now = audioCtx.currentTime;
      const freq = melodyNotes[stepIndex % melodyNotes.length];
      stepIndex += 1;

      const osc = audioCtx.createOscillator();
      const noteGain = audioCtx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now);

      // Gentle bell envelope
      noteGain.gain.setValueAtTime(0.0001, now);
      noteGain.gain.exponentialRampToValueAtTime(0.055, now + 0.08);
      noteGain.gain.exponentialRampToValueAtTime(0.0001, now + 1.9);

      osc.connect(noteGain);
      noteGain.connect(masterGain);
      osc.start(now);
      osc.stop(now + 2.0);
    };

    const startSynth = async () => {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) {
        throw new Error('Web Audio API unavailable');
      }
      if (!audioCtx) {
        audioCtx = new AudioContextClass();
        masterGain = audioCtx.createGain();
        masterGain.gain.value = isMuted ? 0 : 0.7;
        masterGain.connect(audioCtx.destination);
      }
      if (audioCtx.state === 'suspended') {
        await audioCtx.resume();
      }
      if (melodyTimer !== null) {
        window.clearInterval(melodyTimer);
      }
      scheduleSynthNote();
      melodyTimer = window.setInterval(scheduleSynthNote, 820);
    };

    const stopSynth = () => {
      if (melodyTimer !== null) {
        window.clearInterval(melodyTimer);
        melodyTimer = null;
      }
      if (audioCtx && audioCtx.state === 'running') {
        audioCtx.suspend().catch(() => {});
      }
    };

    const startPlayback = async () => {
      try {
        if (hasAudioFile) {
          audioEl.muted = isMuted;
          audioEl.volume = 0.35;
          await audioEl.play();
        } else {
          await startSynth();
        }
        isPlaying = true;
      } catch (_err) {
        isPlaying = false;
        toggleLabel.textContent = 'Audio unavailable';
      }
      syncButtons();
    };

    const stopPlayback = () => {
      if (hasAudioFile) {
        audioEl.pause();
      } else {
        stopSynth();
      }
      isPlaying = false;
      syncButtons();
    };

    toggleBtn.addEventListener('click', () => {
      if (isPlaying) {
        stopPlayback();
      } else {
        startPlayback();
      }
    });

    muteBtn.addEventListener('click', () => {
      isMuted = !isMuted;
      if (hasAudioFile) {
        audioEl.muted = isMuted;
      } else if (masterGain && audioCtx) {
        masterGain.gain.setTargetAtTime(isMuted ? 0 : 0.7, audioCtx.currentTime, 0.05);
      }
      syncButtons();
    });

    window.addEventListener('pagehide', () => {
      if (isPlaying) {
        stopPlayback();
      }
    });

    syncButtons();
  };

  /* ----------------------------------------------------------------------
   * Controlled Floating Hearts Celebration (throttled & CSP-safe)
   * ---------------------------------------------------------------------- */
  const createHeartController = () => {
    const layer = document.getElementById('celebration-layer');
    let isCoolingDown = false;
    let cooldownTimer = null;
    const activeCleanupTimers = new Set();

    const clearHearts = () => {
      if (cooldownTimer !== null) {
        window.clearTimeout(cooldownTimer);
        cooldownTimer = null;
      }
      activeCleanupTimers.forEach((timerId) => window.clearTimeout(timerId));
      activeCleanupTimers.clear();
      isCoolingDown = false;
      if (layer) {
        layer.replaceChildren();
      }
    };

    const triggerBurst = (onCooldownChange) => {
      if (!layer || prefersReducedMotion() || isCoolingDown) {
        return false;
      }

      isCoolingDown = true;
      if (typeof onCooldownChange === 'function') {
        onCooldownChange(true);
      }

      const availableSlots = Math.max(0, MAX_ACTIVE_HEARTS - layer.childElementCount);
      const count = Math.min(BURST_HEART_COUNT, availableSlots);

      for (let i = 0; i < count; i += 1) {
        const heart = document.createElement('span');
        const slot = (i % 15) + 1;
        const delaySlot = (i % 6) + 1;
        const size = HEART_SIZES[i % HEART_SIZES.length];
        const tone = HEART_TONES[i % HEART_TONES.length];
        const glyph = HEART_GLYPHS[i % HEART_GLYPHS.length];

        heart.className = [
          'burst-heart',
          `burst-heart--slot-${slot}`,
          `burst-heart--delay-${delaySlot}`,
          `burst-heart--size-${size}`,
          `burst-heart--tone-${tone}`,
        ].join(' ');
        heart.textContent = glyph;
        heart.setAttribute('aria-hidden', 'true');
        layer.appendChild(heart);

        const removeTimer = window.setTimeout(() => {
          heart.remove();
          activeCleanupTimers.delete(removeTimer);
        }, HEART_LIFETIME_MS);
        activeCleanupTimers.add(removeTimer);
      }

      cooldownTimer = window.setTimeout(() => {
        isCoolingDown = false;
        cooldownTimer = null;
        if (typeof onCooldownChange === 'function') {
          onCooldownChange(false);
        }
      }, CELEBRATION_COOLDOWN_MS);

      return true;
    };

    return { triggerBurst, clearHearts };
  };

  /* ----------------------------------------------------------------------
   * Proposal Experience Flow Controller
   * ---------------------------------------------------------------------- */
  const initProposalExperience = (heartController) => {
    const root = document.getElementById('proposal-experience');
    if (!root) {
      return;
    }

    const stages = {
      message: document.getElementById('stage-message'),
      proposal: document.getElementById('stage-proposal'),
      yes: document.getElementById('stage-yes'),
      no: document.getElementById('stage-no'),
    };

    const dots = {
      message: document.querySelector('[data-step-dot="message"]'),
      proposal: document.querySelector('[data-step-dot="proposal"]'),
      response: document.querySelector('[data-step-dot="response"]'),
    };

    const revealLines = Array.from(document.querySelectorAll('.reveal-line'));
    const skipRevealBtn = document.getElementById('btn-skip-reveal');
    const continueGroup = document.getElementById('continue-group');
    const toProposalBtn = document.getElementById('btn-to-proposal');
    const backToMessageBtn = document.getElementById('btn-back-to-message');
    const yesBtn = document.getElementById('btn-yes');
    const noBtn = document.getElementById('btn-no');
    const moreHeartsBtn = document.getElementById('btn-more-hearts');
    const restartYesBtn = document.getElementById('btn-restart-yes');
    const restartNoBtn = document.getElementById('btn-restart-no');
    const loveNote = document.getElementById('yes-love-note');

    if (!stages.message || !stages.proposal || !stages.yes || !stages.no) {
      return;
    }

    let revealTimers = [];
    let loveNoteTimer = null;

    const clearRevealTimers = () => {
      revealTimers.forEach((timerId) => window.clearTimeout(timerId));
      revealTimers = [];
    };

    const clearLoveNoteTimer = () => {
      if (loveNoteTimer !== null) {
        window.clearTimeout(loveNoteTimer);
        loveNoteTimer = null;
      }
    };

    const updateProgressDots = (stageName) => {
      const activeKey = stageName === 'yes' || stageName === 'no' ? 'response' : stageName;
      const order = ['message', 'proposal', 'response'];
      const activeIndex = order.indexOf(activeKey);

      order.forEach((key, idx) => {
        const dot = dots[key];
        if (!dot) {
          return;
        }
        dot.classList.toggle('step-dot--active', idx === activeIndex);
        dot.classList.toggle('step-dot--done', idx < activeIndex);
        if (idx === activeIndex) {
          dot.setAttribute('aria-current', 'step');
        } else {
          dot.removeAttribute('aria-current');
        }
      });
    };

    const showStage = (stageName, focusHeading = true) => {
      Object.entries(stages).forEach(([key, section]) => {
        const isActive = key === stageName;
        section.hidden = !isActive;
        if (isActive) {
          section.classList.remove('card--entering');
          // Restart entrance animation cleanly
          void section.offsetWidth;
          section.classList.add('card--entering');
        }
      });

      updateProgressDots(stageName);

      if (focusHeading) {
        const activeHeading = stages[stageName].querySelector('h1, h2');
        if (activeHeading) {
          activeHeading.setAttribute('tabindex', '-1');
          activeHeading.focus({ preventScroll: true });
        }
      }

      if (typeof window.scrollTo === 'function') {
        window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
      }
    };

    const markRevealComplete = () => {
      clearRevealTimers();
      revealLines.forEach((line) => line.classList.add('is-visible'));
      if (skipRevealBtn) {
        skipRevealBtn.hidden = true;
      }
      if (continueGroup) {
        continueGroup.classList.add('is-ready');
      }
    };

    const startMessageReveal = () => {
      clearRevealTimers();
      revealLines.forEach((line) => line.classList.remove('is-visible'));
      if (continueGroup) {
        continueGroup.classList.remove('is-ready');
      }

      if (revealLines.length === 0 || prefersReducedMotion()) {
        markRevealComplete();
        return;
      }

      if (skipRevealBtn) {
        skipRevealBtn.hidden = revealLines.length <= 1;
      }

      revealLines.forEach((line, idx) => {
        const delay = idx === 0 ? 180 : 180 + idx * REVEAL_INTERVAL_MS;
        const timerId = window.setTimeout(() => {
          line.classList.add('is-visible');
          if (idx === revealLines.length - 1) {
            markRevealComplete();
          }
        }, delay);
        revealTimers.push(timerId);
      });
    };

    const syncCelebrateButton = (coolingDown) => {
      if (!moreHeartsBtn) {
        return;
      }
      moreHeartsBtn.disabled = coolingDown;
      moreHeartsBtn.textContent = coolingDown ? 'Hearts on the way...' : 'Celebrate again ❤️';
    };

    const handleYes = () => {
      clearRevealTimers();
      clearLoveNoteTimer();
      showStage('yes');

      if (loveNote) {
        if (prefersReducedMotion()) {
          loveNote.classList.remove('is-entering');
          loveNote.classList.add('is-revealed');
        } else {
          loveNote.classList.remove('is-revealed');
          loveNote.classList.add('is-entering');
          loveNoteTimer = window.setTimeout(() => {
            loveNote.classList.remove('is-entering');
            loveNote.classList.add('is-revealed');
            loveNoteTimer = null;
          }, LOVE_NOTE_DELAY_MS);
        }
      }

      heartController.triggerBurst(syncCelebrateButton);
    };

    const handleNo = () => {
      clearRevealTimers();
      clearLoveNoteTimer();
      heartController.clearHearts();
      syncCelebrateButton(false);
      showStage('no');
    };

    const handleRestart = () => {
      clearRevealTimers();
      clearLoveNoteTimer();
      heartController.clearHearts();
      syncCelebrateButton(false);
      if (loveNote) {
        loveNote.classList.remove('is-entering', 'is-revealed');
      }
      showStage('message');
      startMessageReveal();
    };

    if (skipRevealBtn) {
      skipRevealBtn.addEventListener('click', () => {
        markRevealComplete();
        if (toProposalBtn) {
          toProposalBtn.focus({ preventScroll: true });
        }
      });
    }

    if (toProposalBtn) {
      toProposalBtn.addEventListener('click', () => {
        clearRevealTimers();
        showStage('proposal');
      });
    }

    if (backToMessageBtn) {
      backToMessageBtn.addEventListener('click', () => {
        showStage('message');
        markRevealComplete();
      });
    }

    if (yesBtn) {
      yesBtn.addEventListener('click', handleYes);
    }

    if (noBtn) {
      noBtn.addEventListener('click', handleNo);
    }

    if (moreHeartsBtn) {
      moreHeartsBtn.addEventListener('click', () => {
        heartController.triggerBurst(syncCelebrateButton);
      });
    }

    if (restartYesBtn) {
      restartYesBtn.addEventListener('click', handleRestart);
    }

    if (restartNoBtn) {
      restartNoBtn.addEventListener('click', handleRestart);
    }

    // Initial state (progressive enhancement)
    showStage('message', false);
    startMessageReveal();
  };

  /* ----------------------------------------------------------------------
   * Bootstrap
   * ---------------------------------------------------------------------- */
  const init = () => {
    document.documentElement.classList.add('js-enabled');
    initAudioControl();
    const heartController = createHeartController();
    initProposalExperience(heartController);
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
