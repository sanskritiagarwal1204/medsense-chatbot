from medsense import Chatbot
def test_retrieval_runs():
    bot = Chatbot()
    out = bot.answer("I have a sore throat and mild fever")
    assert isinstance(out["text"], str) and len(out["text"]) > 0
    assert isinstance(out["citations"], list)
