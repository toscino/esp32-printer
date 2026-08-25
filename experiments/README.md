# 🧪 Experiments & Jank Lab

This directory is the dedicated home for non-production code, exploratory tests, scratchpads, half-baked prototypes, and experimental snippets.

Keep everything here without worrying about code cleanliness or breaking `src/`!

---

## 📁 Directory Layout

- **`snippets/`**: Isolated snippets of C++/Arduino code, standalone test functions, and experimental logic (e.g. raster graphics rendering, direct socket hacks, alternate BMP decoding algorithms).
- **`scratchpad/`**: Quick notes, test session logs, hardware quirks, and ideas. See [`test_log.md`](file:///c:/Users/ianmb/.gemini/antigravity-ide/scratch/esp32-printer/experiments/scratchpad/test_log.md).
- **`test_payloads/`**: Raw binary ESC/POS dumps, hex strings, sample payloads, and weird edge-case BMP files to test printer tolerance.

---

## 💡 How to use this area

1. **Keep everything**: Did you write a quirky function that didn't work on 80mm paper but worked on 58mm? Drop it into `snippets/` with a note!
2. **Isolate tricky hardware bugs**: Test ESC/POS commands, line-feed behavior, or LED matrix animations here before baking them into `src/`.
3. **No linting/rules required**: Anything goes here. It is deliberately separated from the production firmware build tree.
