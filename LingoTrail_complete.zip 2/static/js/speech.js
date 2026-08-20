window.LingoSpeech = (() => {
  const state = { recognition: null, listening: false };

  function speakText(text, languageCode = "en-US") {
    if (!("speechSynthesis" in window)) {
      return false;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = languageCode;
    utterance.rate = 0.82;
    utterance.pitch = 1;
    window.speechSynthesis.speak(utterance);
    return true;
  }

  function supported() {
    return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
  }

  function listen(expectedLanguage, onResult, onError, onEnd) {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      onError?.("Speech recognition is not supported in this browser. You can still use the typing and listening exercises.");
      return null;
    }
    if (state.recognition) {
      try { state.recognition.stop(); } catch (_) {}
    }

    const recognition = new Recognition();
    recognition.lang = expectedLanguage || "en-US";
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.maxAlternatives = 3;

    recognition.onstart = () => { state.listening = true; };
    recognition.onresult = event => {
      const transcript = event.results[0][0].transcript.trim();
      const confidence = Math.round((event.results[0][0].confidence || 0.8) * 100);
      onResult?.(transcript, confidence);
    };
    recognition.onerror = event => {
      const messages = {
        "not-allowed": "Microphone permission was denied. Allow microphone access in your browser settings and try again.",
        "no-speech": "No speech was detected. Try speaking a little closer to the microphone.",
        "audio-capture": "No microphone could be detected.",
        "network": "Speech recognition needs a network connection in some browsers."
      };
      onError?.(messages[event.error] || "Speech recognition could not start. Please try again.");
    };
    recognition.onend = () => {
      state.listening = false;
      onEnd?.();
    };

    try {
      recognition.start();
      state.recognition = recognition;
      return recognition;
    } catch (err) {
      onError?.("The microphone is busy. Please wait a moment and try again.");
      return null;
    }
  }

  return { speakText, listen, supported, get listening() { return state.listening; } };
})();

window.speakText = window.LingoSpeech.speakText;
