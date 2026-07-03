import os
import re
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from chat_generation_rules import enforce_chat_reply, build_system_prompt
from friend_engine import NewFriendEngine
from main import should_use_english_response


class ChatGenerationRulesTests(unittest.TestCase):
    def test_enforce_chat_reply_removes_hallucinated_memories_and_roman_urdu(self):
        reply = enforce_chat_reply(
            "Wah! Naye log mile. I remember when we learned to ride a bike together. What are you up to today?"
        )

        lowered = reply.lower()
        self.assertNotIn("wah", lowered)
        self.assertNotIn("naye", lowered)
        self.assertNotIn("remember when", lowered)
        self.assertNotIn("ride a bike", lowered)
        self.assertNotIn("jaani", lowered)
        self.assertNotIn("yaar", lowered)

        sentences = [s for s in re.split(r"(?<=[.!?])\s+", reply.strip()) if s]
        self.assertLessEqual(len(sentences), 2)

    def test_build_system_prompt_is_english_only_and_anti_hallucination(self):
        prompt = build_system_prompt(age_group="45-60")
        lowered = prompt.lower()
        self.assertIn("english", lowered)
        self.assertIn("never invent", lowered)
        self.assertIn("shared memories", lowered)
        self.assertIn("2 sentences", lowered)

    def test_build_system_prompt_supports_japanese(self):
        prompt = build_system_prompt(age_group="45-60", language="ja")
        lowered = prompt.lower()
        self.assertIn("japanese", lowered)
        self.assertIn("do not mix languages", lowered)

    def test_friend_engine_uses_english_when_requested(self):
        engine = NewFriendEngine()
        reply = engine.generate_response("travel_plans", "45-60", language="en")
        self.assertIn("New Zealand", reply)
        self.assertNotIn("ニュージーランド", reply)

    def test_friend_engine_uses_japanese_when_requested(self):
        engine = NewFriendEngine()
        reply = engine.generate_response("travel_plans", "45-60", language="ja")
        self.assertIn("ニュージーランド", reply)

    def test_should_use_english_response_respects_selected_language(self):
        self.assertTrue(should_use_english_response("en"))
        self.assertFalse(should_use_english_response("ja"))


if __name__ == "__main__":
    unittest.main()
