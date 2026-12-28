/**
 * FileSure CIN Checker — Frontend Application Script
 * Author: Naga Naresh
 *
 * Handles:
 * - Automatic uppercase normalization & live 21-character segment preview
 * - Asynchronous Flask API validation (`POST /api/validate`)
 * - Dynamic rendering of status banner, error cards, visual breakdown & 6 detail cards
 * - Example CIN cycling, clear, copy result, and copy cURL buttons
 * - Toast notifications, responsive mobile nav, reference tabs & keyboard UX
 */

(function () {
  "use strict";

  const SEGMENT_COLOR_CLASS = {
    listing_status: "seg-listing",
    industry_code: "seg-industry",
    state_code: "seg-state",
    incorporation_year: "seg-year",
    company_type: "seg-type",
    registration_number: "seg-reg",
  };

  const SEGMENT_ICONS = {
    listing_status: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"></polyline><polyline points="16 7 22 7 22 13"></polyline></svg>`,
    industry_code: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 20h20"></path><path d="M5 20V8l5 3V8l5 3V4h4v16"></path></svg>`,
    state_code: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>`,
    incorporation_year: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>`,
    company_type: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"></path><path d="M5 21V7l7-4 7 4v14"></path><path d="M9 9h1m4 0h1m-6 4h1m4 0h1"></path></svg>`,
    registration_number: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="9" x2="20" y2="9"></line><line x1="4" y1="15" x2="20" y2="15"></line><line x1="10" y1="3" x2="8" y2="21"></line><line x1="16" y1="3" x2="14" y2="21"></line></svg>`,
  };

  // DOM References
  const form = document.getElementById("cinForm");
  const cinInput = document.getElementById("cinInput");
  const inputWrapper = document.getElementById("inputWrapper");
  const charCounter = document.getElementById("charCounter");
  const clearInlineBtn = document.getElementById("clearInlineBtn");

  const validateBtn = document.getElementById("validateBtn");
  const btnSpinner = validateBtn.querySelector(".btn-spinner");
  const btnIcon = validateBtn.querySelector(".btn-icon");
  const btnLabel = validateBtn.querySelector(".btn-label");
  const exampleBtn = document.getElementById("exampleBtn");
  const clearBtn = document.getElementById("clearBtn");
  const exampleChips = Array.from(document.querySelectorAll(".example-chip"));

  const resultsRegion = document.getElementById("resultsRegion");
  const statusCard = document.getElementById("statusCard");
  const statusIconWrap = document.getElementById("statusIconWrap");
  const statusPill = document.getElementById("statusPill");
  const statusHeading = document.getElementById("statusHeading");
  const statusMessage = document.getElementById("statusMessage");
  const copyResultBtn = document.getElementById("copyResultBtn");
  const copyBtnLabel = document.getElementById("copyBtnLabel");

  const errorsCard = document.getElementById("errorsCard");
  const errorCountBadge = document.getElementById("errorCountBadge");
  const errorList = document.getElementById("errorList");

  const breakdownCard = document.getElementById("breakdownCard");
  const normalizedCinChip = document.getElementById("normalizedCinChip");
  const segmentStrip = document.getElementById("segmentStrip");
  const detailsGrid = document.getElementById("detailsGrid");

  const toastContainer = document.getElementById("toastContainer");
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  const copyCurlBtn = document.getElementById("copyCurlBtn");
  const curlSnippet = document.getElementById("curlSnippet");

  const guideSlots = [
    { el: document.getElementById("guideListing"), start: 0, end: 1, placeholder: "—" },
    { el: document.getElementById("guideIndustry"), start: 1, end: 6, placeholder: "·····" },
    { el: document.getElementById("guideState"), start: 6, end: 8, placeholder: "··" },
    { el: document.getElementById("guideYear"), start: 8, end: 12, placeholder: "····" },
    { el: document.getElementById("guideType"), start: 12, end: 15, placeholder: "···" },
    { el: document.getElementById("guideReg"), start: 15, end: 21, placeholder: "······" },
  ];

  // State
  let lastResult = null;
  let exampleIndex = 0;

  // Helpers
  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = String(text ?? "");
    return div.innerHTML;
  }

  function showToast(message, type = "info") {
    // Keep at most 2 visible toasts so rapid actions never clutter the UI.
    while (toastContainer.children.length >= 2) {
      toastContainer.firstElementChild.remove();
    }
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.setAttribute("role", "status");
    toast.textContent = message;
    toastContainer.appendChild(toast);

    window.setTimeout(() => {
      toast.classList.add("is-leaving");
      window.setTimeout(() => toast.remove(), 240);
    }, 2800);
  }

  function setLoading(isLoading) {
    validateBtn.disabled = isLoading;
    btnSpinner.hidden = !isLoading;
    btnIcon.style.display = isLoading ? "none" : "";
    btnLabel.textContent = isLoading ? "Validating…" : "Validate CIN";
  }

  function updateLiveGuide(rawValue) {
    const value = rawValue.toUpperCase();
    const len = value.length;

    charCounter.textContent = `${len} / 21 characters`;
    charCounter.classList.toggle("is-exact", len === 21);
    charCounter.classList.toggle("is-over", len > 21);
    clearInlineBtn.hidden = len === 0;

    guideSlots.forEach((slot) => {
      const slice = value.slice(slot.start, slot.end);
      const container = slot.el.parentElement;
      if (slice.length > 0) {
        const expected = slot.end - slot.start;
        slot.el.textContent = slice.padEnd(expected, "·");
        container.classList.add("is-filled");
      } else {
        slot.el.textContent = slot.placeholder;
        container.classList.remove("is-filled");
      }
    });
  }

  function resetValidationState() {
    lastResult = null;
    inputWrapper.classList.remove("has-error", "has-success");
    resultsRegion.hidden = true;
    errorsCard.hidden = true;
    breakdownCard.hidden = true;
    detailsGrid.hidden = true;
    copyResultBtn.classList.remove("copied");
    copyBtnLabel.textContent = "Copy Result";
  }

  function clearAll() {
    cinInput.value = "";
    updateLiveGuide("");
    resetValidationState();
    cinInput.focus();
    showToast("Input and results cleared.", "info");
  }

  function renderResult(data) {
    lastResult = data;
    resultsRegion.hidden = false;

    // Reset and re-trigger subtle entrance animation
    resultsRegion.style.animation = "none";
    void resultsRegion.offsetWidth;
    resultsRegion.style.animation = "";

    const isValid = Boolean(data.valid);
    statusCard.classList.toggle("is-valid", isValid);
    statusCard.classList.toggle("is-invalid", !isValid);
    inputWrapper.classList.toggle("has-success", isValid);
    inputWrapper.classList.toggle("has-error", !isValid);

    if (isValid) {
      statusIconWrap.innerHTML = `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>`;
      statusPill.textContent = "Valid Format";
      statusHeading.textContent = data.cin || "Valid CIN Structure";
    } else {
      statusIconWrap.innerHTML = `<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>`;
      statusPill.textContent = "Invalid Format";
      statusHeading.textContent = data.cin ? `${data.cin}` : "Validation Failed";
    }

    statusMessage.textContent = data.message || "";

    // Errors section
    const errors = Array.isArray(data.errors) ? data.errors : [];
    if (errors.length > 0) {
      errorsCard.hidden = false;
      errorCountBadge.textContent = `${errors.length} ${errors.length === 1 ? "issue" : "issues"}`;
      errorList.innerHTML = errors
        .map(
          (err) => `
          <li class="error-item">
            <div class="error-item-head">
              <span>${escapeHtml(err.field)}</span>
              <span class="error-pos">Pos ${escapeHtml(err.position)}</span>
            </div>
            <div class="error-item-msg">${escapeHtml(err.message)}</div>
          </li>`
        )
        .join("");
    } else {
      errorsCard.hidden = true;
      errorList.innerHTML = "";
    }

    // Visual breakdown + 6 component cards
    const segments = Array.isArray(data.segments) ? data.segments : [];
    if (segments.length > 0) {
      breakdownCard.hidden = false;
      normalizedCinChip.textContent = data.cin;
      segmentStrip.innerHTML = segments
        .map((seg) => {
          const colorCls = SEGMENT_COLOR_CLASS[seg.key] || "seg-reg";
          const invalidCls = seg.valid ? "" : " is-invalid";
          return `
            <div class="seg-pill ${colorCls}${invalidCls}" title="${escapeHtml(seg.label)} (pos ${escapeHtml(seg.position)})">
              <span class="seg-pill-code">${escapeHtml(seg.code)}</span>
              <span class="seg-pill-meta">${escapeHtml(seg.label)} · ${escapeHtml(seg.position)}</span>
            </div>`;
        })
        .join("");

      detailsGrid.hidden = false;
      detailsGrid.innerHTML = segments
        .map((seg) => {
          const icon = SEGMENT_ICONS[seg.key] || "";
          const badgeClass = seg.valid ? "ok" : "bad";
          const badgeLabel = seg.valid ? "✓ Valid format" : "✕ Invalid";
          const cardClass = seg.valid ? "" : " is-invalid";
          return `
            <article class="card detail-card${cardClass}">
              <div class="detail-card-top">
                <div class="detail-icon" aria-hidden="true">${icon}</div>
                <span class="detail-pos-badge">Pos ${escapeHtml(seg.position)}</span>
              </div>
              <h4 class="detail-title">${escapeHtml(seg.label)}</h4>
              <div class="detail-code">${escapeHtml(seg.code)}</div>
              <p class="detail-desc">${escapeHtml(seg.description)}</p>
              <span class="detail-status ${badgeClass}">${badgeLabel}</span>
            </article>`;
        })
        .join("");
    } else {
      breakdownCard.hidden = true;
      detailsGrid.hidden = true;
      segmentStrip.innerHTML = "";
      detailsGrid.innerHTML = "";
    }

    // Reset copy button label
    copyResultBtn.classList.remove("copied");
    copyBtnLabel.textContent = "Copy Result";

    // Smooth scroll to results on smaller viewports
    if (window.innerWidth < 900) {
      resultsRegion.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  async function validateCinRequest(rawValue) {
    const normalized = rawValue.toUpperCase();
    cinInput.value = normalized;
    updateLiveGuide(normalized);

    setLoading(true);
    try {
      const response = await fetch("/api/validate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({ cin: normalized }),
      });

      const data = await response.json();
      if (!response.ok && !data.message) {
        throw new Error(`Server returned HTTP ${response.status}`);
      }

      renderResult(data);
      if (data.valid) {
        showToast("CIN format is valid!", "success");
      } else {
        showToast("Validation found format issue(s).", "error");
      }
    } catch (err) {
      showToast(
        "Unable to reach the validation service. Please check your connection and try again.",
        "error"
      );
      console.error("CIN validation error:", err);
    } finally {
      setLoading(false);
    }
  }

  function formatSummaryForCopy(result) {
    const lines = [
      "=== FileSure CIN Checker Report ===",
      `CIN: ${result.cin || "(empty)"}`,
      `Status: ${result.valid ? "Valid Format" : "Invalid Format"} (Format Check Only)`,
      `Summary: ${result.message}`,
    ];

    if (Array.isArray(result.segments) && result.segments.length > 0) {
      lines.push("", "Extracted Components:");
      result.segments.forEach((seg) => {
        lines.push(
          `- ${seg.label} (Pos ${seg.position}): ${seg.code} — ${seg.description} [${seg.valid ? "OK" : "INVALID"}]`
        );
      });
    }

    if (Array.isArray(result.errors) && result.errors.length > 0) {
      lines.push("", "Validation Issues:");
      result.errors.forEach((err) => {
        lines.push(`- ${err.field} (Pos ${err.position}): ${err.message}`);
      });
    }

    lines.push("", `Disclaimer: ${result.disclaimer}`);
    return lines.join("\n");
  }

  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const helper = document.createElement("textarea");
    helper.value = text;
    helper.style.position = "fixed";
    helper.style.opacity = "0";
    document.body.appendChild(helper);
    helper.focus();
    helper.select();
    document.execCommand("copy");
    helper.remove();
  }

  function loadExample(cinValue, autoValidate = true) {
    cinInput.value = cinValue.toUpperCase();
    updateLiveGuide(cinInput.value);
    if (autoValidate) {
      validateCinRequest(cinInput.value);
    } else {
      cinInput.focus();
    }
  }

  // Event Listeners
  cinInput.addEventListener("input", (event) => {
    const start = event.target.selectionStart;
    const end = event.target.selectionEnd;
    const upper = event.target.value.toUpperCase();
    if (event.target.value !== upper) {
      event.target.value = upper;
      if (start !== null && end !== null) {
        event.target.setSelectionRange(start, end);
      }
    }
    inputWrapper.classList.remove("has-error", "has-success");
    updateLiveGuide(upper);
  });

  cinInput.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && cinInput.value.length > 0) {
      event.preventDefault();
      clearAll();
    }
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    validateCinRequest(cinInput.value);
  });

  clearBtn.addEventListener("click", clearAll);
  clearInlineBtn.addEventListener("click", clearAll);

  exampleBtn.addEventListener("click", () => {
    if (exampleChips.length === 0) return;
    const chip = exampleChips[exampleIndex % exampleChips.length];
    exampleIndex += 1;
    const cin = chip.dataset.cin || "";
    const label = chip.dataset.label || "sample";
    showToast(`Loaded example: ${label}`, "info");
    loadExample(cin, true);
  });

  exampleChips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const cin = chip.dataset.cin || "";
      loadExample(cin, true);
    });
  });

  copyResultBtn.addEventListener("click", async () => {
    if (!lastResult) {
      showToast("Validate a CIN first before copying results.", "info");
      return;
    }
    try {
      await copyText(formatSummaryForCopy(lastResult));
      copyResultBtn.classList.add("copied");
      copyBtnLabel.textContent = "Copied!";
      showToast("Validation report copied to clipboard.", "success");
      window.setTimeout(() => {
        copyResultBtn.classList.remove("copied");
        copyBtnLabel.textContent = "Copy Result";
      }, 2200);
    } catch (err) {
      showToast("Could not copy automatically. Please copy manually.", "error");
      console.error("Clipboard error:", err);
    }
  });

  if (copyCurlBtn && curlSnippet) {
    copyCurlBtn.addEventListener("click", async () => {
      try {
        await copyText(curlSnippet.innerText.trim());
        copyCurlBtn.textContent = "Copied!";
        showToast("cURL command copied.", "success");
        window.setTimeout(() => {
          copyCurlBtn.textContent = "Copy cURL";
        }, 2000);
      } catch (_err) {
        showToast("Unable to copy cURL command.", "error");
      }
    });
  }

  // Reference Code Tabs
  const tabButtons = Array.from(document.querySelectorAll(".tab-btn"));
  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("aria-controls");
      tabButtons.forEach((other) => {
        const isActive = other === btn;
        other.classList.toggle("active", isActive);
        other.setAttribute("aria-selected", String(isActive));
        const panel = document.getElementById(other.getAttribute("aria-controls"));
        if (panel) panel.hidden = other.getAttribute("aria-controls") !== targetId;
      });
    });
  });

  // Mobile Navigation Toggle
  navToggle.addEventListener("click", () => {
    const isOpen = navLinks.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  navLinks.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      navLinks.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });

  // Active nav highlight on scroll
  const sections = ["validator", "structure", "reference", "api-docs"]
    .map((id) => document.getElementById(id))
    .filter(Boolean);

  window.addEventListener(
    "scroll",
    () => {
      const scrollPos = window.scrollY + 120;
      let currentId = "validator";
      sections.forEach((sec) => {
        if (sec.offsetTop <= scrollPos) {
          currentId = sec.id;
        }
      });
      navLinks.querySelectorAll(".nav-link").forEach((link) => {
        link.classList.toggle("active", link.getAttribute("href") === `#${currentId}`);
      });
    },
    { passive: true }
  );

  // Initialize guide on load
  updateLiveGuide(cinInput.value);
})();
