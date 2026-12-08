"""Text-to-speech payload for browsers supporting the Web Speech API."""
import json


def speech_script(text: str) -> str:
    """Return safe JavaScript that speaks a result in French in the user's browser."""
    return """
    <script>
    const utterance = new SpeechSynthesisUtterance(%s);
    utterance.lang = 'fr-FR';
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
    </script>
    """ % json.dumps(str(text), ensure_ascii=False)
