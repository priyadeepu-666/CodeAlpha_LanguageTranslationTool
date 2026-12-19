const sourceText = document.getElementById("sourceText");
const translatedText = document.getElementById("translatedText");
const sourceLang = document.getElementById("sourceLang");
const targetLang = document.getElementById("targetLang");
const statusMsg = document.getElementById("statusMsg");

const translateBtn = document.getElementById("translateBtn");

translateBtn.addEventListener("click", async () => {
  const text = sourceText.value.trim();
  if (!text) {
    statusMsg.textContent = "Please enter some text first.";
    return;
  }

  translateBtn.disabled = true;
  statusMsg.textContent = "Translating...";
  try {
    const res = await fetch("/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text,
        source: sourceLang.value,
        target: targetLang.value,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      statusMsg.textContent = data.error || "Something went wrong.";
      return;
    }
    translatedText.value = data.translated_text;
    statusMsg.textContent = "Done!";
  } catch (err) {
    statusMsg.textContent = "Network error while translating.";
  } finally {
    translateBtn.disabled = false;
  }
});

document.getElementById("swapBtn").addEventListener("click", () => {
  if (sourceLang.value === "auto") return;
  const tempLang = sourceLang.value;
  sourceLang.value = targetLang.value;
  targetLang.value = tempLang;

  const tempText = sourceText.value;
  sourceText.value = translatedText.value;
  translatedText.value = tempText;
});

document.getElementById("copyBtn").addEventListener("click", async () => {
  if (!translatedText.value) return;
  await navigator.clipboard.writeText(translatedText.value);
  statusMsg.textContent = "Copied translated text to clipboard!";
});

document.getElementById("speakBtn").addEventListener("click", () => {
  if (!translatedText.value) return;
  const utterance = new SpeechSynthesisUtterance(translatedText.value);
  utterance.lang = targetLang.value;
  window.speechSynthesis.speak(utterance);
});
