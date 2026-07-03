import random

from chat_generation_rules import enforce_chat_reply


class NewFriendEngine:
    def __init__(self):
        self.session_history = []
        self.matrix = {
            "travel_plans": {
                "8-18": {
                    "en": [
                        "That sounds exciting. What kind of trip are you planning?",
                        "A trip like that sounds fun. What are you looking forward to most?"
                    ],
                    "ja": [
                        "それは楽しそうですね。どんな旅行プランですか？",
                        "そんな旅は楽しそうですね。何が一番楽しみですか？"
                    ]
                },
                "18-30": {
                    "en": [
                        "New Zealand sounds exciting. What kind of trip are you planning?",
                        "That sounds like a big trip. Are you going with friends or traveling solo?"
                    ],
                    "ja": [
                        "ニュージーランドはすごく魅力的ですね。どんな旅行プランですか？",
                        "とても大きな旅ですね。友達と行く予定ですか、それとも一人で行く予定ですか？"
                    ]
                },
                "30-45": {
                    "en": [
                        "That sounds like a memorable trip. What made you choose that destination?",
                        "A trip like that sounds refreshing. What are you most excited about?"
                    ],
                    "ja": [
                        "素敵な旅ですね。どうしてその場所を選んだのですか？",
                        "そんな旅は気持ちがよさそうですね。何が一番楽しみですか？"
                    ]
                },
                "45-60": {
                    "en": [
                        "New Zealand sounds like an amazing place to visit. What made you choose it?",
                        "That sounds like a wonderful getaway. What are you most excited about there?"
                    ],
                    "ja": [
                        "ニュージーランドは素敵な場所ですね。どうしてそこを選んだのですか？",
                        "とても良い休暇になりそうですね。そこで一番楽しみにしていることは何ですか？"
                    ]
                }
            },
            "returning_status": {
                "8-18": {
                    "en": [
                        "Welcome back. How have you been?",
                        "Good to see you again. What have you been up to?"
                    ],
                    "ja": [
                        "おかえりなさい。最近どうでしたか？",
                        "また会えてうれしいです。最近何をしていましたか？"
                    ]
                },
                "18-30": {
                    "en": [
                        "Welcome back. How have you been?",
                        "It is good to see you again. What has been going on lately?"
                    ],
                    "ja": [
                        "おかえりなさい。最近どうでしたか？",
                        "また会えてうれしいです。最近何がありましたか？"
                    ]
                },
                "30-45": {
                    "en": [
                        "Welcome back. How has your week been?",
                        "It is good to see you again. What has been keeping you busy?"
                    ],
                    "ja": [
                        "おかえりなさい。今週はどうでしたか？",
                        "また会えてうれしいです。最近何に忙しいですか？"
                    ]
                },
                "45-60": {
                    "en": [
                        "Welcome back. How is your week going so far?",
                        "Good to have you here again. What has been keeping you busy lately?"
                    ],
                    "ja": [
                        "おかえりなさい。今週はどうですか？",
                        "またお会いできてうれしいです。最近忙しいことはありますか？"
                    ]
                }
            },
            "vague_problem": {
                "8-18": {
                    "en": [
                        "I am here to listen. What would you like to talk about?",
                        "I am here with you. What is on your mind today?"
                    ],
                    "ja": [
                        "話を聞かせてください。何をお話したいですか？",
                        "ここにいます。今日は何を考えていますか？"
                    ]
                },
                "18-30": {
                    "en": [
                        "I am here to listen. What would you like to talk about?",
                        "I am here with you. What is on your mind today?"
                    ],
                    "ja": [
                        "話を聞かせてください。何をお話したいですか？",
                        "ここにいます。今日は何を考えていますか？"
                    ]
                },
                "30-45": {
                    "en": [
                        "I am here to listen. What would you like to share today?",
                        "I am here with you. What has been on your mind lately?"
                    ],
                    "ja": [
                        "話を聞かせてください。今日は何を共有したいですか？",
                        "ここにいます。最近何を考えていますか？"
                    ]
                },
                "45-60": {
                    "en": [
                        "I am here to listen. What would you like to share today?",
                        "I am here with you. What has been on your mind lately?"
                    ],
                    "ja": [
                        "話を聞かせてください。今日は何を共有したいですか？",
                        "ここにいます。最近何を考えていますか？"
                    ]
                }
            }
        }

    def generate_response(self, user_intent, age_group, previous_topic=None, language="en"):
        context_key = user_intent

        if previous_topic == "travel_plans" and user_intent == "im_back":
            context_key = "returning_status"

        if context_key not in self.matrix:
            context_key = "vague_problem"

        age_group_variants = self.matrix[context_key].get(
            age_group,
            {
                "en": ["I am here to listen. What would you like to talk about?", "I am here with you. What is on your mind today?"],
                "ja": ["話を聞かせてください。何をお話したいですか？", "ここにいます。今日は何を考えていますか？"]
            }
        )
        requested_language = (language or "en").lower()
        if requested_language not in {"en", "ja"}:
            requested_language = "en"

        possible_responses = age_group_variants.get(requested_language, age_group_variants.get("en", []))

        available_responses = [r for r in possible_responses if r not in self.session_history]
        if not available_responses:
            available_responses = possible_responses

        final_response = available_responses[0]

        self.session_history.append(final_response)
        if len(self.session_history) > 3:
            self.session_history.pop(0)

        return enforce_chat_reply(final_response)


if __name__ == "__main__":
    bot = NewFriendEngine()
    print("Bot (18-30):", bot.generate_response(user_intent="travel_plans", age_group="18-30"))
    print("Bot (45-60):", bot.generate_response(user_intent="im_back", age_group="45-60", previous_topic="travel_plans"))
    print("Fallback Check:", bot.generate_response(user_intent="unknown_tag", age_group="18-30"))