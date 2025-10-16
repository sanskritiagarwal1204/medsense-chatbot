from medsense import Chatbot
def test_triage_levels():
    bot = Chatbot()
    low = bot.answer("I have a mild cough", severity=1, duration_days=1, age_group="Adult")
    med = bot.answer("I have a bad cough and fever", severity=6, duration_days=2, age_group="Adult")
    high = bot.answer("I have chest pain", severity=3, duration_days=0, age_group="Adult")
    assert "self-care" in low["triage"]["level"] or "primary" in low["triage"]["level"]
    assert "primary care" in med["triage"]["level"]
    assert "urgent" in high["triage"]["level"]
