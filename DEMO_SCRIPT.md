# Project Demonstration Video Script (3–5 Minutes)

**Presenter:** Naga Naresh  
**Project:** FileSure CIN Checker  
**Target Duration:** ~4 minutes  

---

## 0:00 – 0:30 | 1. Introduction

> "Hello everyone, I'm **Naga Naresh**, and this is **CIN Checker**, a full-stack web application I built for the FileSure internship take-home assignment.  
> It allows users to validate the format of any 21-character Indian Corporate Identity Number — or CIN — and instantly decode its 6 structural components through a clean, responsive dashboard."

*Screen action:* Show the homepage hero and navigation bar on desktop.

---

## 0:30 – 1:05 | 2. Problem Statement & Important Scope

> "Every Indian company registered with the Ministry of Corporate Affairs receives a 21-character CIN like `L01631KA2010PTC096843`. Looking at it as one long string makes it difficult to read or spot typos.  
> The goal of this tool is to validate whether a CIN follows the official 21-character MCA structure and break it into readable pieces.  
> Importantly, the app clearly displays a disclaimer that this is **format validation only** — it never invents company names or claims live MCA registration verification without an official database."

*Screen action:* Scroll slightly to highlight the live 21-character segment tracker and the amber disclaimer banner.

---

## 1:05 – 1:35 | 3. Technologies Used & Architecture

> "On the backend, I used **Python 3** and **Flask**, separating the pure validation engine in `validator.py` from the web routes and REST API in `app.py`.  
> On the frontend, I built a responsive dashboard using **HTML5**, custom **CSS3** inspired by FileSure's purple-and-white branding, and clean **Vanilla JavaScript** with zero heavy frameworks.  
> For quality assurance, I wrote **78 automated tests using pytest**."

*Screen action:* Briefly show the project folder tree in your editor (`app.py`, `validator.py`, `templates/`, `static/`, `tests/`).

---

## 1:35 – 2:20 | 4. Live CIN Validation & Information Extraction

> "Let's test a valid-format CIN. I'll click the **Example CIN** button — notice how it populates the input, converts everything to uppercase automatically, updates the `21 / 21 characters` counter, and fills the live segment preview.  
> When I click **Validate CIN**, the button shows a loading animation while sending a `POST` request to `/api/validate`.  
> Here's the result: a green **Valid Format** banner, a color-coded visual breakdown, and **6 dashboard cards** extracting:
> 1. Listing Status (`L` — Listed Company),
> 2. Industry Code (`01631` — 5-digit NIC code),
> 3. State Code (`KA` — Karnataka),
> 4. Incorporation Year (`2010`),
> 5. Company Type (`PTC` — Private Limited Company), and
> 6. ROC Registration Number (`096843`).  
> I can also click **Copy Result** to copy the full formatted report with a toast notification."

*Screen action:* Click Example CIN, show valid cards, click Copy Result (showing toast). Click one more example chip (e.g., `U85110DL2021OPC378912`).

---

## 2:20 – 3:05 | 5. Error Handling & Edge Cases

> "Good validation needs clear, helpful errors. Let me demonstrate a few edge cases:
> - **Empty input:** Clicking Validate on an empty field shows a friendly message asking for a 21-character CIN.
> - **Special characters or spaces:** Pasting `L01631-KA-2010-PTC-096843` immediately identifies the invalid hyphen character.
> - **Wrong length:** Entering fewer than 21 characters reports the exact count received and how many characters are missing.
> - **Invalid component values:** Entering `Z00000XX2099XYZ000000` catches all 6 mistakes simultaneously — invalid listing status, placeholder `00000` industry code, unknown state `XX`, future year `2099`, invalid company type `XYZ`, and `000000` registration number — highlighting every bad card in red."

*Screen action:* Test empty submit, hyphenated input, short input, and `Z00000XX2099XYZ000000`. Then click **Clear** (or press `Esc`).

---

## 3:05 – 3:45 | 6. Backend, Frontend Integration & Automated Tests

> "Behind the scenes, the frontend calls `POST /api/validate` with JSON and renders the structured response dynamically while enforcing a strict Content Security Policy with zero inline JavaScript.  
> Users can also browse the full **MCA Code Reference** tabs for state codes and company types, and view the live **API Docs** section.  
> Here in the terminal, running `pytest -v` executes all 78 tests — covering valid CINs, all company types, legacy state codes, boundary years, invalid characters, and every Flask API endpoint — passing in under half a second."

*Screen action:* Switch tabs in Reference Codes, briefly scroll to API Docs, then show `pytest -v` passing in the terminal.

---

## 3:45 – 4:15 | 7. Responsive Layout & Conclusion

> "Finally, let me shrink the browser window to show the mobile layout — the navigation collapses into a clean hamburger menu and the cards stack cleanly for tablets and phones.  
> The project is ready for deployment with `Procfile`, `render.yaml`, `runtime.txt`, and a `/health` endpoint.  
> Thank you for watching — I'm Naga Naresh, and I'd love your feedback on CIN Checker!"

*Screen action:* Resize browser or toggle DevTools mobile viewport, open mobile menu, then return to homepage and conclude.

---

## Recording & Upload Instructions

### Recommended Setup
- **Resolution:** `1920×1080` (1080p) or `1280×720` (720p), landscape, zoomed to 100% browser scale.
- **Audio:** Clear microphone in a quiet room (check input level with a 10-second test clip first).
- **Privacy Check:** Close unrelated browser tabs, hide bookmarks bar, mute desktop notifications, and ensure no API keys or personal emails appear on screen.
- **App to Show:** Record against your **live deployed Render URL** once deployed so evaluators see the public app working end to end.

### Recording Options (Windows)
1. **Loom (fastest — records + hosts link in one step):**
   - Install Loom Desktop or the Chrome extension → choose **Screen + Audio** → record for 3–5 minutes → stop to get a shareable link automatically.
2. **OBS Studio (best quality, free):**
   - Add **Display Capture** (or **Window Capture**) + **Mic/Aux Audio** → click **Start Recording** → saves `.mp4` locally.
3. **Windows Snipping Tool / Xbox Game Bar (`Win + G`):**
   - Built into Windows 11/10 for quick screen + mic capture saved to `Videos\Captures`.

### Upload & Verification
- **YouTube (Recommended):** Go to YouTube Studio → **Create → Upload videos** → set Visibility to **Unlisted** (so anyone with the link can watch without logging in) → copy the final `youtu.be/...` or `youtube.com/watch?v=...` link.
- **Google Drive alternative:** Upload `.mp4` → click **Share → Anyone with the link (Viewer)** → copy the link.
- **Verify before submitting:** Open the video link in an **Incognito / Private window** and confirm both video and audio play cleanly from start to finish.
- **Do not claim a video exists until it has actually been recorded, uploaded, and verified.**

