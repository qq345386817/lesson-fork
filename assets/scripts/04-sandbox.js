/* LessonFork 3-Mode Interactive Live Sandbox */
(function () {
  const root = document.querySelector("[data-sandbox]");
  const dataEl = document.getElementById("sandbox-data");
  if (!root || !dataEl) return;

  let data;
  try {
    data = JSON.parse(dataEl.textContent);
  } catch {
    return;
  }

  // --- Mode 1: Step-by-Step Reader vs Raw Wall of Text ---
  const readerView = root.querySelector("[data-reader-view]");
  const rawView = root.querySelector("[data-raw-view]");
  const modeBtns = Array.from(root.querySelectorAll("[data-reader-mode]"));
  const stepLabel = root.querySelector("[data-step-label]");
  const stepFill = root.querySelector("[data-step-fill]");
  const stepEyebrow = root.querySelector("[data-step-eyebrow]");
  const stepTitle = root.querySelector("[data-step-title]");
  const stepBody = root.querySelector("[data-step-body]");
  const stepCallout = root.querySelector("[data-step-callout]");
  const quizWrap = root.querySelector("[data-step-quiz]");
  const prevBtn = root.querySelector("[data-step-prev]");
  const nextBtn = root.querySelector("[data-step-next]");

  let stepIndex = 0;

  function renderStep() {
    const steps = data.steps || [];
    if (!steps.length) return;
    const step = steps[stepIndex];
    const pct = Math.round(((stepIndex + 1) / steps.length) * 100);
    if (stepLabel) stepLabel.textContent = `${stepIndex + 1} / ${steps.length}`;
    if (stepFill) stepFill.style.width = `${pct}%`;
    if (stepEyebrow) stepEyebrow.textContent = step.eyebrow;
    if (stepTitle) stepTitle.textContent = step.title;
    if (stepBody) stepBody.textContent = step.body;

    if (stepCallout) {
      if (step.callout) {
        stepCallout.textContent = step.callout;
        stepCallout.hidden = false;
      } else {
        stepCallout.hidden = true;
      }
    }

    if (quizWrap) {
      quizWrap.innerHTML = "";
      if (step.quiz) {
        const prompt = document.createElement("p");
        prompt.style.fontWeight = "600";
        prompt.style.marginTop = "0.85rem";
        prompt.textContent = step.quiz.prompt;
        const opts = document.createElement("div");
        opts.className = "quiz-options";
        const fb = document.createElement("p");
        fb.className = "quiz-feedback";
        fb.hidden = true;

        step.quiz.options.forEach((label, idx) => {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "quiz-opt";
          btn.textContent = label;
          btn.addEventListener("click", () => {
            opts.querySelectorAll(".quiz-opt").forEach((el) => {
              el.classList.remove("is-correct", "is-wrong");
            });
            if (idx === step.quiz.correct) {
              btn.classList.add("is-correct");
              fb.style.color = "var(--emerald)";
              fb.textContent = step.quiz.explanation;
            } else {
              btn.classList.add("is-wrong");
              fb.style.color = "#C93A2B";
              fb.textContent = step.quiz.retry;
            }
            fb.hidden = false;
          });
          opts.appendChild(btn);
        });
        quizWrap.appendChild(prompt);
        quizWrap.appendChild(opts);
        quizWrap.appendChild(fb);
        quizWrap.hidden = false;
      } else {
        quizWrap.hidden = true;
      }
    }

    if (prevBtn) prevBtn.disabled = stepIndex === 0;
    if (nextBtn) {
      nextBtn.textContent =
        stepIndex === steps.length - 1 ? data.btnRestart : data.btnNext;
    }
  }

  modeBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const mode = btn.getAttribute("data-reader-mode");
      modeBtns.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      if (readerView && rawView) {
        readerView.hidden = mode === "raw";
        rawView.hidden = mode !== "raw";
      }
    });
  });

  if (prevBtn) {
    prevBtn.addEventListener("click", () => {
      if (stepIndex > 0) {
        stepIndex -= 1;
        renderStep();
      }
    });
  }
  if (nextBtn) {
    nextBtn.addEventListener("click", () => {
      stepIndex = (stepIndex + 1) % data.steps.length;
      renderStep();
    });
  }
  renderStep();

  // --- Mode 2: Interactive Python Pyodide Temperature Simulator ---
  const tempSlider = root.querySelector("[data-temp-slider]");
  const tempVal = root.querySelector("[data-temp-val]");
  const runBtn = root.querySelector("[data-nb-run]");
  const stdoutEl = root.querySelector("[data-nb-stdout]");
  const chartEl = root.querySelector("[data-nb-chart]");
  const codeTempEl = root.querySelector("[data-code-temp]");

  function softmax(logits, temp) {
    const scaled = logits.map((x) => Math.exp(x / temp));
    const total = scaled.reduce((a, b) => a + b, 0);
    return scaled.map((v) => Math.round((v / total) * 1000) / 10);
  }

  function runKernelCell() {
    const temp = tempSlider ? parseFloat(tempSlider.value) : 0.2;
    const logits = [2.6, 1.8, 1.1, 0.7];
    const probs = softmax(logits, temp);
    const tokens = ['"JSON"', '"table"', '"list"', '"note"'];

    if (tempVal) tempVal.textContent = temp.toFixed(1);
    if (codeTempEl) codeTempEl.textContent = temp.toFixed(1);
    if (stdoutEl) {
      stdoutEl.textContent =
        `[Pyodide 3.12 · 18ms]\n` +
        `temperature = ${temp.toFixed(1)}\n` +
        `top_token   = ${tokens[0]} (${probs[0].toFixed(1)}%)\n` +
        `entropy     = ${(1.0 - probs[0] / 100).toFixed(2)}`;
    }
    if (chartEl) {
      chartEl.innerHTML = "";
      tokens.forEach((tok, i) => {
        const row = document.createElement("div");
        row.className = "nb-bar-row";
        row.innerHTML =
          `<span>${tok.replace(/"/g, "")}</span>` +
          `<div class="nb-bar-track"><div class="nb-bar-fill" style="width:${probs[i]}%"></div></div>` +
          `<span style="text-align:right">${probs[i].toFixed(1)}%</span>`;
        chartEl.appendChild(row);
      });
    }
  }

  if (tempSlider) tempSlider.addEventListener("input", runKernelCell);
  if (runBtn) runBtn.addEventListener("click", runKernelCell);
  runKernelCell();

  // --- Mode 3: Featured Repos + 50+ Languages Pack Estimator ---
  const repoBtns = Array.from(root.querySelectorAll("[data-repo-id]"));
  const langBtns = Array.from(root.querySelectorAll("[data-pack-lang]"));
  const summaryTitle = root.querySelector("[data-pack-title]");
  const summaryStats = root.querySelector("[data-pack-stats]");

  let activeRepo = data.repos && data.repos[0] ? data.repos[0].id : "";
  let activeLang = data.defaultPackLang || "EN";

  function renderPack() {
    const repo = (data.repos || []).find((r) => r.id === activeRepo);
    if (!repo) return;
    if (summaryTitle) summaryTitle.textContent = `${repo.title} · ${activeLang}`;
    if (summaryStats) summaryStats.textContent = `${repo.lessons} · ${repo.notebooks} · ${repo.size} · ${repo.sha}`;
  }

  repoBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeRepo = btn.getAttribute("data-repo-id");
      repoBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
      renderPack();
    });
  });
  langBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeLang = btn.getAttribute("data-pack-lang");
      langBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
      renderPack();
    });
  });
  renderPack();
})();
