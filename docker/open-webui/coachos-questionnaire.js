(() => {
  const VERSION = "2026-06-09.2";
  const START = "COACHOS_QUESTION_START";
  const END = "COACHOS_QUESTION_END";
  const ACTIVE_CLASS = "coachos-choice-active";
  const processed = new WeakSet();
  const panels = new Map();
  let activeQuestion = null;

  window.CoachOSQuestionnaire = {
    version: VERSION,
    scan,
    panels
  };

  const style = document.createElement("style");
  style.textContent = `
    .coachos-question-panel {
      margin: 14px 0 4px;
      padding: 12px;
      border: 1px solid rgba(148, 163, 184, 0.35);
      border-radius: 12px;
      background: rgba(248, 250, 252, 0.92);
      color: #111827;
      max-width: 760px;
    }
    .dark .coachos-question-panel {
      background: rgba(31, 41, 55, 0.72);
      color: #f9fafb;
      border-color: rgba(75, 85, 99, 0.72);
    }
    .coachos-question-title {
      font-size: 13px;
      font-weight: 650;
      line-height: 1.35;
      margin-bottom: 10px;
    }
    .coachos-question-options {
      display: grid;
      gap: 8px;
    }
    .coachos-question-option {
      width: 100%;
      text-align: left;
      border: 1px solid rgba(17, 24, 39, 0.12);
      border-radius: 10px;
      padding: 10px 12px;
      background: #ffffff;
      color: #111827;
      cursor: pointer;
      font-size: 14px;
      line-height: 1.35;
      transition: border-color 120ms ease, background 120ms ease, transform 120ms ease;
    }
    .coachos-question-option:hover {
      border-color: rgba(37, 99, 235, 0.55);
      background: #eff6ff;
    }
    .coachos-question-option:active {
      transform: translateY(1px);
    }
    .coachos-question-option[disabled] {
      cursor: default;
      opacity: 0.62;
      background: #f3f4f6;
    }
    .dark .coachos-question-option {
      background: rgba(17, 24, 39, 0.9);
      color: #f9fafb;
      border-color: rgba(75, 85, 99, 0.8);
    }
    .dark .coachos-question-option:hover {
      background: rgba(30, 58, 138, 0.45);
      border-color: rgba(96, 165, 250, 0.75);
    }
    .coachos-question-helper {
      margin-top: 9px;
      font-size: 12px;
      color: #6b7280;
    }
    .dark .coachos-question-helper {
      color: #9ca3af;
    }
    .coachos-question-answered {
      margin-top: 9px;
      font-size: 12px;
      font-weight: 600;
      color: #2563eb;
    }
    .dark .coachos-question-answered {
      color: #93c5fd;
    }
    body.${ACTIVE_CLASS} textarea,
    body.${ACTIVE_CLASS} input[placeholder*="Message"],
    body.${ACTIVE_CLASS} [contenteditable="true"] {
      opacity: 0.55;
    }
  `;
  document.head.appendChild(style);

  function normalizeText(text) {
    return String(text || "")
      .replace(/\u00a0/g, " ")
      .replace(/\r\n/g, "\n");
  }

  function extractProtocolText(text) {
    const normalized = normalizeText(text);
    const startIndex = normalized.indexOf(START);
    const endIndex = normalized.indexOf(END);
    if (startIndex < 0 || endIndex <= startIndex) return null;

    return normalized
      .slice(startIndex + START.length, endIndex)
      .replace(/^```(?:json)?/i, "")
      .replace(/```$/i, "")
      .trim();
  }

  function parsePayload(text) {
    const jsonText = extractProtocolText(text);
    if (!jsonText) return null;

    try {
      const payload = JSON.parse(jsonText);
      if (!payload || payload.type !== "coachos.question") return null;
      if (!payload.id) payload.id = `coachos-${Math.random().toString(36).slice(2)}`;
      if (!payload.mode) payload.mode = payload.options?.length ? "single_choice" : "free_text";
      return payload;
    } catch (error) {
      console.warn("[CoachOS] Invalid question payload", error);
      return null;
    }
  }

  function textNodesContaining(marker) {
    const nodes = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node = walker.nextNode();

    while (node) {
      if (normalizeText(node.nodeValue).includes(marker)) nodes.push(node);
      node = walker.nextNode();
    }

    return nodes;
  }

  function commonElement(startNode, endNode) {
    const endParent = endNode.parentElement;
    let current = startNode.parentElement;

    while (current && current !== document.body && current !== document.documentElement) {
      if (current.contains(endParent)) return current;
      current = current.parentElement;
    }

    return null;
  }

  function findProtocolElement() {
    const startNodes = textNodesContaining(START);
    const endNodes = textNodesContaining(END);

    for (const startNode of startNodes) {
      for (const endNode of endNodes) {
        const candidate = commonElement(startNode, endNode);
        if (!candidate || processed.has(candidate)) continue;
        if (parsePayload(candidate.innerText || candidate.textContent || "")) return candidate;
      }
    }

    const candidates = Array.from(document.querySelectorAll("article, section, main, [data-message-id], [data-testid], .markdown, .prose, div, pre, code, p, span"))
      .filter((node) => {
        if (processed.has(node)) return false;
        const text = node.innerText || node.textContent || "";
        return text.includes(START) && text.includes(END);
      });

    return candidates
      .sort((a, b) => (a.innerText || a.textContent || "").length - (b.innerText || b.textContent || "").length)
      .find((node) => parsePayload(node.innerText || node.textContent || ""));
  }

  function getComposer() {
    const visible = (element) => {
      if (!element) return false;
      const rect = element.getBoundingClientRect();
      return rect.width > 0 && rect.height > 0;
    };

    return Array.from(document.querySelectorAll("textarea, [contenteditable='true'], input[type='text']"))
      .filter(visible)
      .sort((a, b) => b.getBoundingClientRect().top - a.getBoundingClientRect().top)[0] || null;
  }

  function setComposerLocked(locked) {
    document.body.classList.toggle(ACTIVE_CLASS, locked);

    for (const element of document.querySelectorAll("textarea, input[placeholder*='Message'], [contenteditable='true']")) {
      if (locked) {
        element.setAttribute("aria-disabled", "true");
        if ("disabled" in element && element.tagName !== "TEXTAREA") element.disabled = true;
      } else {
        element.removeAttribute("aria-disabled");
        if ("disabled" in element) element.disabled = false;
      }
    }
  }

  function setComposerValue(value) {
    const composer = getComposer();
    if (!composer) return false;

    composer.focus();
    if (composer.matches("[contenteditable='true']")) {
      composer.textContent = value;
    } else {
      const setter = Object.getOwnPropertyDescriptor(composer.constructor.prototype, "value")?.set;
      if (setter) setter.call(composer, value);
      else composer.value = value;
    }

    composer.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: value }));
    composer.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }

  function submitComposer() {
    const composer = getComposer();
    if (!composer) return false;

    const form = composer.closest("form");
    if (form) {
      const event = new Event("submit", { bubbles: true, cancelable: true });
      form.dispatchEvent(event);
      if (!event.defaultPrevented && typeof form.requestSubmit === "function") form.requestSubmit();
      return true;
    }

    const box = composer.closest("div") || document.body;
    const buttons = Array.from(box.querySelectorAll("button:not([disabled])"));
    const sendButton = buttons.reverse().find((button) => {
      const label = `${button.getAttribute("aria-label") || ""} ${button.title || ""} ${button.textContent || ""}`.toLowerCase();
      return label.includes("send") || label.includes("invia") || button.querySelector("svg");
    });

    if (sendButton) {
      sendButton.click();
      return true;
    }

    composer.dispatchEvent(new KeyboardEvent("keydown", {
      key: "Enter",
      code: "Enter",
      bubbles: true,
      cancelable: true
    }));
    return true;
  }

  function answerText(payload, option) {
    return [
      `Risposta: ${option.label}`,
      "",
      `[coachos_answer ${JSON.stringify({
        question_id: payload.id,
        value: option.value ?? option.label,
        label: option.label
      })}]`
    ].join("\n");
  }

  function renderPanel(payload, protocolElement) {
    if (panels.has(payload.id)) return;

    const panel = document.createElement("div");
    panel.className = "coachos-question-panel";
    panel.dataset.coachosQuestionId = payload.id;

    const title = document.createElement("div");
    title.className = "coachos-question-title";
    title.textContent = payload.question || "Seleziona una risposta";
    panel.appendChild(title);

    const options = Array.isArray(payload.options) ? payload.options : [];
    const isChoice = ["single_choice", "multiple_choice"].includes(payload.mode) && options.length > 0;

    if (isChoice) {
      const optionList = document.createElement("div");
      optionList.className = "coachos-question-options";

      for (const option of options) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "coachos-question-option";
        button.textContent = option.label || String(option.value);
        button.addEventListener("click", () => {
          for (const other of optionList.querySelectorAll("button")) other.disabled = true;
          setComposerLocked(false);
          setComposerValue(answerText(payload, option));
          submitComposer();
          const answered = document.createElement("div");
          answered.className = "coachos-question-answered";
          answered.textContent = `Risposta inviata: ${option.label || option.value}`;
          panel.appendChild(answered);
          activeQuestion = null;
        });
        optionList.appendChild(button);
      }

      panel.appendChild(optionList);
      const helper = document.createElement("div");
      helper.className = "coachos-question-helper";
      helper.textContent = "Scegli una risposta per continuare.";
      panel.appendChild(helper);
    } else {
      const helper = document.createElement("div");
      helper.className = "coachos-question-helper";
      helper.textContent = payload.placeholder || "Rispondi liberamente nella chat.";
      panel.appendChild(helper);
    }

    const container = protocolElement.closest("[data-message-id], article, .markdown, .prose, pre, code, p, div") || protocolElement;
    container.style.display = "none";
    container.insertAdjacentElement("afterend", panel);
    panels.set(payload.id, panel);

    if (isChoice && payload.input !== "enabled") {
      activeQuestion = payload.id;
      setComposerLocked(true);
    }
  }

  function scan() {
    const node = findProtocolElement();
    if (!node) {
      if (!activeQuestion) setComposerLocked(false);
      return;
    }

    const payload = parsePayload(node.innerText || node.textContent || "");
    processed.add(node);
    if (payload) renderPanel(payload, node);
  }

  document.addEventListener("keydown", (event) => {
    if (!activeQuestion) return;
    const target = event.target;
    if (target && (target.matches?.("textarea, input, [contenteditable='true']"))) {
      event.preventDefault();
      event.stopPropagation();
    }
  }, true);

  document.addEventListener("input", (event) => {
    if (!activeQuestion) return;
    const target = event.target;
    if (target && (target.matches?.("textarea, input, [contenteditable='true']"))) {
      event.preventDefault();
      event.stopPropagation();
    }
  }, true);

  new MutationObserver(() => window.requestAnimationFrame(scan)).observe(document.documentElement, {
    childList: true,
    subtree: true,
    characterData: true
  });

  window.addEventListener("load", scan);
  window.setInterval(scan, 1000);
})();
