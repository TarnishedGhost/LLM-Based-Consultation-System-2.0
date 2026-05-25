from pathlib import Path


def test_voice_ui_contains_speech_api_controls():
    html = Path("static/index.html").read_text(encoding="utf-8")
    assert "startVoiceInput" in html
    assert "SpeechRecognition" in html
    assert "webkitSpeechRecognition" in html
    assert "speechSynthesis" in html
    assert "uk-UA" in html
