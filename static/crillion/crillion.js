//the following was generated with the help of claude and then modified
(function () {
    "use strict";

    const root = document.getElementById("crillion");
    const sea = document.getElementById("cr-sea");
    const MAX_SCORE = Number(root.dataset.maxScore);       // 1200
    const COUNT = Number(root.dataset.count);               // 6
    const SCREENS = ["cr-start", "cr-play", "cr-between", "cr-results"];
    const WARN_SECONDS = 10;                                // clock turns amber
    const URGENT_SECONDS = 5;                               // crimson + heartbeat
    const CRITICAL_SECONDS = 3;                             // card trembles, faster alarm

    // The dive: one zone deeper per prompt. Index 0 is the surface, the last is the bottom.
    const ZONES = [
        { name: "The Surface", feet: 0 },
        { name: "Sunlight Zone", feet: 400 },
        { name: "Twilight Zone", feet: 1800 },
        { name: "Midnight Zone", feet: 6500 },
        { name: "The Abyss", feet: 13000 },
        { name: "The Trench", feet: 24000 },
        { name: "The Bottom", feet: 36000 },
    ];
    /** The zone for `level` prompts deep (0 to COUNT), whatever COUNT is. */
    const zoneFor = (level) => ZONES[Math.round((Math.min(level, COUNT) / COUNT) * (ZONES.length - 1))];

    const $ = (id) => document.getElementById(id);
    const input = $("cr-input");
    const playCard = $("cr-play");

    // Everything the page knows. The server stays the source of truth.
    const state = {
        phase: "loading",   // "start" | "play" | "sending" | "between" | "results"
        slot: 0,            // which prompt (0-based) is current or next
        total: 0,
        history: [],        // [{slot, outcome, tier, points}] for finished prompts
        done: false,
        limit: 25,
        deadline: 0,        // performance.now() time when the current prompt's clock hits 0
        timerId: null,
        lastSecond: null,
        lastPressure: -1,
        busy: false,
        nextReadyAt: 0,     // ignore "Next" until then, so a held-down Enter can't skip a screen
        results: null,
        level: 0,           // how many zones deep the scene currently is
    };

    // ---------- small helpers ----------

    const REDUCED_MOTION = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    /** Restart a CSS animation class (removing it, forcing a reflow, adding it again). */
    function replay(el, cls) {
        el.classList.remove(cls);
        void el.offsetWidth;
        el.classList.add(cls);
    }

    /** Show one screen; a screen that wasn't already showing sinks in. */
    function show(screen) {
        SCREENS.forEach((id) => {
            const el = $(id);
            const wasHidden = el.hidden;
            el.hidden = id !== screen;
            if (id === screen && wasHidden) replay(el, "cr-enter");
        });
        if (screen !== "cr-start") requestAnimationFrame(() => keepInView($(screen)));
    }

    /**
     * Scroll just enough that `el` is fully on screen, so nobody has to scroll
     * by hand. A card taller than the screen lines up with the top instead.
     */
    function keepInView(el) {
        // Use the layout position, not getBoundingClientRect(): the card is still
        // sliding in (a transform) when this runs, which would throw the numbers off.
        let docTop = 0;
        for (let n = el; n; n = n.offsetParent) docTop += n.offsetTop;
        const r = { top: docTop - window.scrollY, height: el.offsetHeight };
        r.bottom = r.top + r.height;
        const pad = 14, view = window.innerHeight;
        let by = 0;
        if (r.height > view - pad * 2 || r.top < pad) by = r.top - pad;
        else if (r.bottom > view - pad) by = r.bottom - view + pad;
        if (Math.abs(by) > 2) window.scrollBy({ top: by, behavior: REDUCED_MOTION ? "auto" : "smooth" });
    }

    /** Count a number up (or down) to `to`. Instant if motion is reduced. */
    function animateNumber(el, to, from = Number(el.textContent.replace(/,/g, "")) || 0, ms = 700) {
        cancelAnimationFrame(el._countId);
        const fmt = (n) => Math.round(n).toLocaleString("en-US");
        if (REDUCED_MOTION || from === to) {
            el.textContent = fmt(to);
            return;
        }
        const start = performance.now();
        const step = (t) => {
            const k = Math.min(1, (t - start) / ms);
            const eased = 1 - Math.pow(1 - k, 3);             // ease-out
            el.textContent = fmt(from + (to - from) * eased);
            if (k < 1) el._countId = requestAnimationFrame(step);
        };
        el._countId = requestAnimationFrame(step);
    }

    let messageTimer = null;
    function message(text, ms = 2200) {
        const box = $("cr-message");
        box.textContent = text;
        box.classList.add("show");
        clearTimeout(messageTimer);
        if (ms) messageTimer = setTimeout(() => box.classList.remove("show"), ms);
    }

    /** Set a tier mark's class: "tier-crillion", "tier-miss", or blank for "not played yet". */
    function setMark(el, tier, extra = "") {
        el.className = `cr-mark ${extra} ${tier ? `tier-${tier}` : ""}`.trim();
    }

    /** fetch() + JSON in one call. Returns {ok, status, data}. */
    async function api(url, options = {}) {
        try {
            const res = await fetch(url, {
                method: options.method || "GET",
                headers: { "Content-Type": "application/json", Accept: "application/json" },
                body: options.body ? JSON.stringify(options.body) : undefined,
            });
            const data = await res.json().catch(() => ({}));
            return { ok: res.ok, status: res.status, data };
        } catch (err) {
            return { ok: false, status: 0, data: { error: "Network error. Check your connection." } };
        }
    }

    // ---------- sound (Web Audio, made on the fly: no files) ----------

    const Sound = {
        ctx: null,
        on: (() => {
            try { return localStorage.getItem("crillion-sound") !== "off"; } catch (e) { return true; }
        })(),
        /** Browsers only allow audio after a click or key press, so this runs from button handlers. */
        unlock() {
            if (!this.on) return;
            const AC = window.AudioContext || window.webkitAudioContext;
            if (!AC) return;
            if (!this.ctx) this.ctx = new AC();
            if (this.ctx.state === "suspended") this.ctx.resume();
        },
        toggle() {
            this.on = !this.on;
            try { localStorage.setItem("crillion-sound", this.on ? "on" : "off"); } catch (e) { /* private mode */ }
            if (this.on) this.unlock();
            return this.on;
        },
        /** One tone with a quick attack and an exponential fade. */
        tone(freq, { at = 0, dur = 0.15, vol = 0.2, type = "sine", glideTo = null } = {}) {
            if (!this.on || !this.ctx) return;
            const t = this.ctx.currentTime + at;
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freq, t);
            if (glideTo) osc.frequency.exponentialRampToValueAtTime(glideTo, t + dur);
            gain.gain.setValueAtTime(0.0001, t);
            gain.gain.exponentialRampToValueAtTime(vol, t + 0.012);
            gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
            osc.connect(gain).connect(this.ctx.destination);
            osc.start(t);
            osc.stop(t + dur + 0.05);
        },
        tick(loud) { this.tone(loud ? 1500 : 1200, { dur: 0.04, vol: loud ? 0.05 : 0.025, type: "square" }); },
        heartbeat() {                                    // lub-dub
            this.tone(70, { dur: 0.16, vol: 0.55, glideTo: 45 });
            this.tone(62, { at: 0.17, dur: 0.14, vol: 0.4, glideTo: 40 });
        },
        /** Sonar ping for each tier the light passes: lower the deeper it goes. */
        ping(level) {
            const f = 880 * Math.pow(0.84, level);
            this.tone(f, { dur: 0.5, vol: 0.14 });
            this.tone(f, { at: 0.16, dur: 0.4, vol: 0.04 });     // faint echo
        },
        sink() { this.tone(220, { dur: 1.2, vol: 0.12, type: "triangle", glideTo: 55 }); },
        good(rare) {
            const notes = rare ? [523, 659, 784, 1047] : [523, 784];
            notes.forEach((f, i) => this.tone(f, { at: i * 0.09, dur: 0.5, vol: 0.12, type: "triangle" }));
        },
        bad() { this.tone(110, { dur: 0.5, vol: 0.25, type: "sawtooth", glideTo: 55 }); },
    };

    function buzz(ms) {
        if (Sound.on && navigator.vibrate) navigator.vibrate(ms);
    }

    // ---------- the dive: depth, score and progress marks ----------

    /** Sink (or rise) the scene to `level` zones deep, with a rush of streaks when going down. */
    function setDepth(level) {
        level = Math.max(0, Math.min(COUNT, level));
        const zone = zoneFor(level);
        sea.style.setProperty("--depth", (level / COUNT).toFixed(3));
        if (level > state.level && state.phase !== "loading") {
            replay(sea, "plunge");
            Sound.sink();
            replay($("cr-zone"), "changed");
        }
        state.level = level;
        animateNumber($("cr-depth"), zone.feet, undefined, 1600);
        $("cr-zone").textContent = zone.name;
    }

    function updateProgress() {
        animateNumber($("cr-total"), state.total);
        const finished = state.history.length;
        $("cr-dots").style.setProperty("--done", COUNT > 1 ? Math.min(1, finished / (COUNT - 1)) : 1);
        document.querySelectorAll(".cr-dot").forEach((dot, i) => {
            const h = state.history.find((x) => x.slot === i);
            dot.classList.toggle("current", !h && i === state.slot && !state.done);
            setMark(dot.querySelector(".cr-mark"), h ? h.tier || "miss" : "");
            dot.title = h ? `Prompt ${i + 1}: ${h.points} points` : `Prompt ${i + 1}`;
        });
    }

    // ---------- loading / resuming ----------

    async function load() {
        const { ok, data } = await api("/crillion/state");
        if (!ok) {
            message(data.error || "Couldn't load Crillion. Try refreshing.", 0);
            return;
        }
        $("cr-date").textContent = data.dateLabel;
        $("cr-start-date").textContent = data.dateLabel;
        Object.assign(state, { total: data.total, history: data.history, slot: data.slot, done: data.done });
        updateProgress();

        if (data.slot !== 0 || data.current || data.done) leaveStart();
        if (data.done) return showResults();
        if (data.current) return startPrompt(data.current);   // a prompt was running: resume its clock
        setDepth(data.history.length);
        state.phase = data.slot === 0 ? "start" : "between";
        if (data.slot === 0) {
            show("cr-start");
            // preventScroll: focusing used to jump the page down to the button on load.
            $("cr-start-btn").focus({ preventScroll: true });
        } else {
            showBetween(null);                                  // mid-game refresh between prompts
        }
    }

    // ---------- starting a prompt ----------

    /**
     * Start/Next button. On phones the keyboard only opens if the input is
     * focused DURING the tap, so the prompt card is shown and the input focused
     * right away, synchronously, and THEN the prompt is fetched.
     */
    async function nextPrompt() {
        if (state.busy || performance.now() < state.nextReadyAt) return;
        Sound.unlock();
        state.busy = true;
        leaveStart();
        resetPlayCard();
        show("cr-play");
        $("cr-prompt").textContent = "…";
        $("cr-count").textContent = `Prompt ${state.slot + 1} of ${COUNT}`;
        $("cr-difficulty").textContent = "";
        $("cr-seconds").textContent = "";
        input.value = "";
        input.disabled = false;
        input.focus();

        const { ok, status, data } = await api("/crillion/next", { method: "POST" });
        state.busy = false;
        if (!ok) {
            if (status === 409) return load();                  // already finished (e.g. another tab)
            message(data.error || "Something went wrong.");
            return showBetween(null);
        }
        startPrompt(data);
    }

    /** Leave the one-screen landing view: the depth gauge and score appear. */
    function leaveStart() {
        if (!root.classList.contains("at-start")) return;
        root.classList.remove("at-start");
        replay(document.querySelector(".cr-panel"), "cr-enter");
        window.scrollTo({ top: 0 });
    }

    function resetPlayCard() {
        playCard.classList.remove("warn", "urgent", "critical", "drowned");
        sea.classList.remove("urgent", "critical");
        sea.style.setProperty("--pressure", 0);
        state.lastPressure = -1;
        $("cr-flood").style.transform = "translateY(100%)";
        $("cr-timer-bar").style.transform = "scaleX(1)";
    }

    /** Show a running prompt and start the timer from the server's secondsLeft. */
    function startPrompt(p) {
        state.phase = "play";
        state.slot = p.slot;
        state.limit = p.timeLimit;
        resetPlayCard();
        show("cr-play");
        setDepth(p.slot + 1);                      // each prompt sinks you one zone
        $("cr-count").textContent = `Prompt ${p.slot + 1} of ${COUNT}`;
        $("cr-difficulty").textContent = p.difficulty;
        $("cr-difficulty").className = `cr-chip ${p.difficulty}`;
        $("cr-prompt").textContent = p.text;
        replay($("cr-prompt"), "cr-enter");
        input.disabled = false;
        input.focus();
        updateProgress();
        // The clock really lives on the server. This just shows it. secondsLeft
        // already accounts for any time that passed before a refresh.
        state.deadline = performance.now() + p.secondsLeft * 1000;
        state.lastSecond = null;
        cancelAnimationFrame(state.timerId);
        tick();
    }

    /** Redraws the clock ~60 times a second; at 0 the prompt is submitted empty. */
    function tick() {
        const left = Math.max(0, state.deadline - performance.now()) / 1000;
        const frac = left / state.limit;
        $("cr-timer-bar").style.transform = `scaleX(${frac})`;
        // The water rises to about 85% of the card, so the input stays above it until the very end.
        $("cr-flood").style.transform = `translateY(${(15 + frac * 85).toFixed(2)}%)`;

        // Pressure: the darkness closes in, mostly over the last half of the clock.
        const pressure = Math.round(Math.min(1, Math.max(0, 1 - frac * 1.6)) * 50) / 50;
        if (pressure !== state.lastPressure) {
            sea.style.setProperty("--pressure", pressure);
            state.lastPressure = pressure;
        }

        const sec = Math.ceil(left);
        if (sec !== state.lastSecond) {
            state.lastSecond = sec;
            onSecond(sec);
        }
        if (left <= 0) {
            playCard.classList.add("drowned");
            submitAnswer(true);   // out of time: whatever was typed but not entered doesn't count
            return;
        }
        state.timerId = requestAnimationFrame(tick);
    }

    /** Runs once per whole second on the clock: colors, heartbeat, ticks. */
    function onSecond(sec) {
        $("cr-seconds").textContent = sec;
        const urgent = sec <= URGENT_SECONDS;
        const critical = sec <= CRITICAL_SECONDS;
        playCard.classList.toggle("warn", sec <= WARN_SECONDS && !urgent);
        playCard.classList.toggle("urgent", urgent);
        playCard.classList.toggle("critical", critical && !REDUCED_MOTION);
        sea.classList.toggle("urgent", urgent);
        sea.classList.toggle("critical", critical);
        if (sec <= 0) return;
        if (urgent) {
            replay($("cr-seconds"), "beat");
            Sound.heartbeat();
            if (critical) buzz(40);
        } else {
            Sound.tick(sec <= WARN_SECONDS);
            if (sec <= WARN_SECONDS) replay($("cr-seconds"), "beat");
        }
    }

    // ---------- answering ----------

    async function submitAnswer(timedOut) {
        if (state.phase !== "play" || state.busy) return;
        const text = timedOut ? "" : input.value.trim();
        if (!timedOut && !text) {                // Enter on an empty box: nudge, keep the clock running
            replay(input, "shake");
            return;
        }
        state.phase = "sending";
        state.busy = true;
        cancelAnimationFrame(state.timerId);
        input.disabled = true;

        const { ok, data } = await api("/crillion/answer", { method: "POST", body: { slot: state.slot, answer: text } });
        state.busy = false;
        sea.classList.remove("urgent", "critical");
        sea.style.setProperty("--pressure", 0);
        if (!ok) {
            message(data.error || "Something went wrong.");
            return load();                       // resync with the server's view
        }
        // The header score and progress marks wait until the reveal lands (see finishReveal).
        state.total = data.total;
        state.done = data.done;
        state.history.push({ slot: data.slot, outcome: data.outcome, tier: data.tier, points: data.points });
        state.slot = data.slot + 1;
        showBetween(data, text);
    }

    // ---------- between prompts: the sounding ----------

    const LEVELS = [...document.querySelectorAll(".cr-level")];   // shallow (Tourist) to deep (Crillion)
    const TIER_ORDER = LEVELS.map((li) => li.dataset.tier);

    /** A pause that ends early if the player skips the reveal. */
    function pause(ms) {
        if (state.skipReveal || REDUCED_MOTION) return Promise.resolve();
        return new Promise((resolve) => {
            state.wakeReveal = resolve;
            setTimeout(resolve, ms);
        });
    }

    /** Move the light to the middle of level `i` (or just above the first level when i is -1). */
    function moveProbe(i, stepMs) {
        const box = $("cr-sounding");
        box.style.setProperty("--step", `${stepMs}ms`);
        const boxTop = box.getBoundingClientRect().top;
        let y = 0, reach = 0;
        if (i >= 0) {
            const r = LEVELS[i].getBoundingClientRect();
            const lineTop = -14, lineHeight = box.offsetHeight + 14 - 18;   // matches the CSS line
            y = r.top - boxTop + r.height / 2 - lineTop;
            reach = Math.min(1, y / lineHeight);
        } else {
            y = 18;
        }
        $("cr-probe").style.setProperty("--y", `${y}px`);
        box.style.setProperty("--reach", reach);
    }

    function resetSounding() {
        const box = $("cr-sounding");
        box.classList.remove("fizzle", "landed");
        box.style.setProperty("--step", "0ms");
        box.style.setProperty("--reach", 0);
        $("cr-probe").style.setProperty("--y", "0px");
        box.classList.remove("hesitate");
        box.querySelectorAll(".cr-ripple").forEach((r) => r.remove());
        LEVELS.forEach((li) => li.classList.remove("passed", "hit", "ping"));
        $("cr-between").style.setProperty("--sink", 0);
        const tally = $("cr-feedback-detail");
        tally.classList.remove("tally", "bump");
        delete tally.dataset.tier;
    }

    /** Everything that happens when the light reaches level i. */
    function hitLevel(i) {
        const li = LEVELS[i], card = $("cr-between"), box = $("cr-sounding");
        li.classList.add("passed");
        replay(li, "ping");
        Sound.ping(i);
        // Sonar ripple at the light, in this tier's color.
        const ripple = document.createElement("span");
        ripple.className = "cr-ripple";
        ripple.style.top = `${parseFloat($("cr-probe").style.getPropertyValue("--y")) - 14}px`;
        ripple.style.setProperty("--c", getComputedStyle(li).getPropertyValue("--c"));
        box.append(ripple);
        setTimeout(() => ripple.remove(), 1000);
        // The card darkens and jolts harder the deeper it goes.
        card.style.setProperty("--sink", ((i + 1) / LEVELS.length).toFixed(2));
        card.style.setProperty("--jolt", `${2 + i * 1.6}px`);
        replay(card, "jolt");
        if (i >= 2) buzz(15 + i * 8);
        if (i >= 3) replay(sea, "plunge");
        // The tally climbs to this level's points.
        const tally = $("cr-feedback-detail");
        tally.classList.add("tally");
        tally.dataset.tier = li.dataset.tier;
        tally.textContent = `+${li.dataset.points}`;
        replay(tally, "bump");
    }

    /**
     * The screen between prompts. With a result, a light sinks past each tier
     * it earned, pinging lower and slowing down as it goes, and lands on the
     * answer's tier (or fizzles out for a miss). Then the points, the header
     * score and the "Dive deeper" button appear. Tap or Enter skips ahead.
     */
    async function showBetween(result, typed = "") {
        const card = $("cr-between");
        const revealId = (state.revealId = (state.revealId || 0) + 1);
        state.skipReveal = false;
        card.className = "cr-card cr-between";
        resetSounding();
        $("cr-feedback-detail").textContent = "";
        $("cr-feedback-detail").classList.remove("cr-pop");
        setNextText();

        if (!result) {                                    // mid-game refresh: no reveal to play
            state.phase = "between";
            $("cr-sounding").hidden = true;
            $("cr-feedback-tier").textContent = `Prompt ${state.slot + 1} of ${COUNT}`;
            $("cr-feedback-title").textContent = "Ready to go deeper?";
            updateProgress();
            show("cr-between");
            return readyForNext();
        }

        state.phase = "revealing";
        $("cr-sounding").hidden = false;
        card.classList.add("revealing");
        $("cr-feedback-tier").textContent = "Sounding…";
        $("cr-feedback-title").textContent = result.outcome === "timeout" ? "Out of air" : `“${typed}”`;
        show("cr-between");

        const target = result.outcome === "accepted" ? TIER_ORDER.indexOf(result.tier) : -1;
        await pause(450);
        if (target < 0) {
            // A miss: the light drops a little, flickers red and goes out.
            moveProbe(-1, 500);
            await pause(700);
            if (revealId !== state.revealId) return;
            if (!state.skipReveal) {
                $("cr-sounding").classList.add("fizzle");
                await pause(500);
            }
            Sound.bad();
            buzz(120);
        } else {
            const box = $("cr-sounding");
            for (let i = 0; i <= target; i++) {
                // Each drop takes a little longer than the last.
                const step = 340 + i * 90;
                moveProbe(i, step);
                await pause(step);
                if (revealId !== state.revealId) return;
                if (state.skipReveal) break;
                hitLevel(i);
                // "Will it go deeper?" From the second level on, the light trembles
                // before deciding. It trembles the same way whether or not it stops,
                // so there's no way to tell until it moves.
                if (i >= 1 && i < LEVELS.length - 1) {
                    await pause(250);
                    box.classList.add("hesitate");
                    await pause(380 + i * 150);
                    box.classList.remove("hesitate");
                    if (revealId !== state.revealId) return;
                    if (state.skipReveal) break;
                } else {
                    await pause(200);
                }
            }
        }
        if (revealId !== state.revealId) return;
        finishReveal(result);
    }

    function finishReveal(result) {
        const card = $("cr-between");
        const tier = result.tier || "miss";
        const target = result.outcome === "accepted" ? TIER_ORDER.indexOf(result.tier) : -1;
        state.phase = "between";
        card.classList.remove("revealing");
        card.classList.add(`tier-${tier}`);

        // Snap to the final state (this is also where a skipped reveal lands).
        if (target >= 0) {
            moveProbe(target, 0);
            LEVELS.forEach((li, i) => li.classList.toggle("passed", i <= target));
            LEVELS[target].classList.add("hit");
            $("cr-sounding").classList.add("landed");
            $("cr-feedback-tier").textContent = result.tierName;
            $("cr-feedback-title").textContent = result.display;
            Sound.good(result.tier === "crillion" || result.tier === "thesis");
            if (result.tier === "crillion") {
                replay(card, "cr-burst");
                buzz([60, 40, 60]);
            }
        } else {
            $("cr-sounding").classList.add("fizzle");
            $("cr-feedback-tier").textContent = result.outcome === "rejected" ? "Not on our list" : "Out of air";
            if (result.outcome === "rejected") $("cr-feedback-title").textContent = "Nothing down here.";
        }
        const tally = $("cr-feedback-detail");
        tally.textContent = `+${result.points}`;
        if (target >= 0) {
            tally.dataset.tier = result.tier;
            card.style.setProperty("--sink", ((target + 1) / LEVELS.length).toFixed(2));
        }
        replay(tally, "cr-pop");
        updateProgress();                                 // now the header score counts up
        readyForNext();
    }

    /** Skip the sounding straight to its result. */
    function skipReveal() {
        if (state.phase !== "revealing") return;
        state.skipReveal = true;
        if (state.wakeReveal) state.wakeReveal();
    }

    function setNextText() {
        if (state.done) {
            $("cr-next-zone").textContent = "That was your last breath. Time to see how you did.";
        } else {
            const next = zoneFor(state.slot + 1);
            $("cr-next-zone").textContent =
                `Next: ${next.name}, ${next.feet.toLocaleString("en-US")} ft. The clock starts when you dive.`;
        }
        $("cr-next-btn").innerHTML = state.done
            ? "See your dive log"
            : 'Dive deeper <span aria-hidden="true">↓</span>';
    }

    function readyForNext() {
        state.nextReadyAt = performance.now() + 450;
        $("cr-next-btn").focus({ preventScroll: true });   // so Enter presses it
    }

    // ---------- results + share ----------

    async function showResults() {
        const { ok, data } = await api("/crillion/results");
        if (!ok) {
            message(data.error || "Couldn't load results.");
            return;
        }
        state.phase = "results";
        state.results = data;
        state.done = true;
        state.total = data.total;
        state.slot = COUNT;
        state.history = data.items.map((i) => ({ slot: i.slot, outcome: i.outcome, tier: i.tier, points: i.points }));
        updateProgress();
        setDepth(COUNT);

        $("cr-results-date").textContent = data.dateLabel;
        animateNumber($("cr-final-total"), data.total, 0, 1200);
        const pct = Math.round((100 * data.total) / data.maxScore);
        const rare = data.items.filter((i) => i.tier === "crillion").length;
        $("cr-final-line").textContent = rare
            ? `${pct}% of a perfect dive, with ${rare} one-in-a-crillion find${rare > 1 ? "s" : ""}.`
            : `${pct}% of a perfect dive.`;

        const list = $("cr-result-list");
        list.replaceChildren(...data.items.map((item, i) => resultItem(item, i)));
        $("cr-share-text").hidden = true;
        show("cr-results");
    }

    /** One <li> on the results screen, built with textContent only. Rows rise in one by one. */
    function resultItem(item, i = 0) {
        const li = document.createElement("li");
        li.className = "cr-result";
        li.style.animationDelay = `${i * 90}ms`;

        const mark = document.createElement("span");
        setMark(mark, item.tier || "miss", "cr-pop");
        mark.style.animationDelay = `${250 + i * 90}ms`;
        mark.setAttribute("role", "img");
        mark.setAttribute("aria-label", item.tierName || "Miss");

        const head = document.createElement("div");
        const depth = document.createElement("span");
        depth.className = "cr-result-depth";
        depth.textContent = zoneFor(item.slot + 1).name;
        const prompt = document.createElement("span");
        prompt.className = "cr-result-prompt";
        prompt.textContent = item.text;
        head.append(depth, prompt);

        const pts = document.createElement("span");
        pts.className = "cr-result-points";
        pts.textContent = `+${item.points}`;

        const answer = document.createElement("p");
        answer.className = "cr-result-answer";
        if (item.outcome === "accepted") {
            const strong = document.createElement("strong");
            strong.textContent = item.display;
            answer.append(strong, ` · ${item.tierName}`);
        } else if (item.outcome === "rejected") {
            answer.textContent = `“${item.yourText}” wasn't on our list`;
        } else {
            answer.textContent = "Ran out of air";
        }

        const top = document.createElement("p");
        top.className = "cr-result-top";
        top.textContent = item.top3.length
            ? "Most common: " + item.top3.map((t) => `${t.display} ${t.pct}%`).join(" · ")
            : "Nobody has given an accepted answer to this one yet.";

        li.append(mark, head, pts, answer, top);
        return li;
    }

    /**
     * The share text, with no answers in it:
     *   Crillion Dec 6 · 410/600
     *   ◔◑○✦●◕
     */
    function buildShareText() {
        const r = state.results;
        return `Crillion ${r.dateLabel} · ${r.total}/${r.maxScore}\n${r.items.map((i) => i.emoji).join("")}`;
    }

    async function share() {
        const text = buildShareText();
        try {
            await navigator.clipboard.writeText(text);   // needs https or localhost
            message("Copied!");
        } catch (err) {
            const box = $("cr-share-text");               // fallback: let them copy it by hand
            box.value = text;
            box.hidden = false;
            box.select();
            message("Couldn't copy. Select the text below.");
        }
    }

    // ---------- wiring ----------

    function syncSoundButton() {
        const btn = $("cr-sound");
        btn.setAttribute("aria-pressed", String(Sound.on));
        btn.textContent = Sound.on ? "Sound on" : "Sound off";
    }
    $("cr-sound").addEventListener("click", () => {
        Sound.toggle();
        syncSoundButton();
        input.focus();                                    // keep typing without losing the clock
    });
    syncSoundButton();

    $("cr-start-btn").addEventListener("click", nextPrompt);
    $("cr-next-btn").addEventListener("click", () => (state.done ? showResults() : nextPrompt()));
    $("cr-form").addEventListener("submit", (e) => {
        e.preventDefault();                               // no page reload
        Sound.unlock();
        submitAnswer(false);
    });
    $("cr-share").addEventListener("click", share);
    // Tap the card, or press Enter/Space, to skip the sounding.
    $("cr-between").addEventListener("click", skipReveal);
    document.addEventListener("keydown", (e) => {
        if (state.phase === "revealing" && !e.repeat && (e.key === "Enter" || e.key === " ")) {
            e.preventDefault();
            skipReveal();
        }
    });

    load();
})();
