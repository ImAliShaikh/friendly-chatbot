import os  # type: ignore
import requests  # type: ignore
import json  # type: ignore
import logging  # type: ignore
import re  # type: ignore
from dotenv import load_dotenv  # type: ignore
from groq import Groq  # type: ignore
from chat_generation_rules import enforce_chat_reply  # type: ignore

load_dotenv()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HF_TOKEN = os.getenv("HF_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")


class HuggingFaceModelService:
    def __init__(self):
        self.headers = {
            "Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}
        self.groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

        # Define the models provided
        self.model_ids = {
            "tahamueed23_sentiment": "tahamueed23/roman-urdu-sentiment",
            "tahamueed23_cardiffnlp": "tahamueed23/fine_tuned_cardiffnlp_urdu_and_roman-urdu",
            "daniyalcreates_sentiment": "DaniyalCreates/roman-urdu-sentiment-xlmroberta",
            "khubaib01_sentiment": "Khubaib01/roman-urdu-sentiment-xlm-r",
            "khubaib01_emotion": "Khubaib01/roman-urdu-emotion-xlmr-v2",
            "mahwizzzz_classification": "mahwizzzz/RomanUrduClassification",
            "davidschulte_esm": "davidschulte/ESM_roman_urdu_default",
            "mradermacher_gguf_sentiment": "mradermacher/urdu-roman-urdu-sentiment-GGUF",
            "mradermacher_gguf_llama2": "mradermacher/llama-2-7b-RomanUrduEng-tuned-GGUF"
        }

    def _query_api(self, model_id: str, text: str):
        """Helper to query the Hugging Face serverless Inference API."""
        url = f"https://api-inference.huggingface.co/models/{model_id}"
        payload = {"inputs": text}
        try:
            response = requests.post(
                url, headers=self.headers, json=payload, timeout=10)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 503:
                # Model is loading on HF servers, wait/retry or return error
                # info
                logger.warning(
                    f"Model {model_id} is loading. Response: {
                        response.text}")
                return {
                    "error": "Model is loading on Hugging Face servers. Please try again in a few seconds."}
            else:
                logger.error(
                    f"Error querying {model_id}: Status {
                        response.status_code}, Body: {
                        response.text}")
                return {"error": f"HF API Error: {response.status_code}"}
        except Exception as e:
            logger.error(f"Exception while querying {model_id}: {str(e)}")
            return {"error": str(e)}

    def analyze_sentiment_tahamueed23(self, text: str):
        """Model 1: tahamueed23/roman-urdu-sentiment"""
        res = self._query_api(self.model_ids["tahamueed23_sentiment"], text)
        return self._normalize_sentiment(
            res, "tahamueed23/roman-urdu-sentiment")

    def analyze_sentiment_cardiffnlp(self, text: str):
        """Model 3: tahamueed23/fine_tuned_cardiffnlp_urdu_and_roman-urdu"""
        res = self._query_api(self.model_ids["tahamueed23_cardiffnlp"], text)
        return self._normalize_sentiment(
            res, "tahamueed23/fine_tuned_cardiffnlp_urdu_and_roman-urdu")

    def analyze_sentiment_daniyalcreates(self, text: str):
        """Model 4: DaniyalCreates/roman-urdu-sentiment-xlmroberta"""
        res = self._query_api(self.model_ids["daniyalcreates_sentiment"], text)
        return self._normalize_sentiment(
            res, "DaniyalCreates/roman-urdu-sentiment-xlmroberta")

    def analyze_sentiment_khubaib01(self, text: str):
        """Model 6: Khubaib01/roman-urdu-sentiment-xlm-r"""
        res = self._query_api(self.model_ids["khubaib01_sentiment"], text)
        return self._normalize_sentiment(
            res, "Khubaib01/roman-urdu-sentiment-xlm-r")

    def analyze_emotion_khubaib01(self, text: str):
        """Model 7: Khubaib01/roman-urdu-emotion-xlmr-v2"""
        res = self._query_api(self.model_ids["khubaib01_emotion"], text)
        # Parse emotions
        if isinstance(res, list) and len(res) > 0 and isinstance(res[0], list):
            predictions = res[0]
            # Find max score emotion
            best = max(predictions, key=lambda x: x.get("score", 0))
            return {
                "model": "Khubaib01/roman-urdu-emotion-xlmr-v2",
                "emotion": best.get("label", "unknown"),
                "score": best.get("score", 0.0),
                "all_emotions": {p["label"]: p["score"] for p in predictions}
            }
        return {"model": "Khubaib01/roman-urdu-emotion-xlmr-v2",
                "emotion": "neutral/unknown", "score": 1.0, "error": str(res)}

    def analyze_sentiment_mahwizzzz(self, text: str):
        """Model 8: mahwizzzz/RomanUrduClassification"""
        res = self._query_api(self.model_ids["mahwizzzz_classification"], text)
        return self._normalize_sentiment(
            res, "mahwizzzz/RomanUrduClassification")

    def analyze_sentiment_davidschulte(self, text: str):
        """Model 9: davidschulte/ESM_roman_urdu_default"""
        res = self._query_api(self.model_ids["davidschulte_esm"], text)
        return self._normalize_sentiment(
            res, "davidschulte/ESM_roman_urdu_default")

    def _normalize_sentiment(self, api_response, model_name):
        """Normalizes various sentiment model output schemas."""
        if isinstance(api_response, dict) and "error" in api_response:
            return {"model": model_name, "sentiment": "neutral",
                    "score": 0.5, "error": api_response["error"]}

        # Expecting format: [[{"label": "...", "score": ...}, ...]]
        if isinstance(api_response, list) and len(api_response) > 0:
            predictions = api_response[0] if isinstance(
                api_response[0], list) else api_response
            if len(predictions) > 0:
                best = max(predictions, key=lambda x: x.get("score", 0))
                label = best.get("label", "neutral").lower()
                score = best.get("score", 0.5)

                # Standardize label names
                # Standard labels map: pos/positive/label_1/label_2 ->
                # positive, neg/negative/label_0 -> negative
                standard_label = "neutral"
                if label in ["pos", "positive", "label_1", "label_2", "joy"]:
                    standard_label = "positive"
                elif label in ["neg", "negative", "label_0", "sadness", "anger", "fear"]:
                    standard_label = "negative"

                return {
                    "model": model_name,
                    "sentiment": standard_label,
                    "score": score,
                    "raw_label": label,
                    "raw_predictions": predictions
                }

        return {"model": model_name, "sentiment": "neutral",
                "score": 0.5, "error": f"Invalid format: {str(api_response)}"}

    def query_gguf_sentiment(self, text: str):
        """Model 2: mradermacher/urdu-roman-urdu-sentiment-GGUF
        In a local environment without a running llama.cpp server, we simulate this GGUF model's
        expected classification behavior via Groq's Llama-3 model instructed to act like the GGUF model.
        """
        # If user has a local llama-cpp file, we could load it. For universal
        # compatibility, we query Llama-3 with a targeted prompt.
        if not self.groq_client:
            return {"model": "mradermacher/urdu-roman-urdu-sentiment-GGUF",
                    "sentiment": "neutral", "score": 0.5, "error": "Groq not initialized"}

        try:
            response = self.groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a concise English sentiment classifier. Respond with exactly one JSON object containing 'sentiment' ('positive', 'negative', or 'neutral') and 'score' (float between 0 and 1). Do not include any markdown formatting or backticks, just raw JSON."},
                    {"role": "user", "content": text}
                ],
                max_tokens=60,
                temperature=0.0
            )
            raw_content = response.choices[0].message.content.strip()
            # Clean up backticks if model generated any
            if raw_content.startswith("```"):
                raw_content = re.sub(r"^```json\s*", "", raw_content)
                raw_content = re.sub(r"\s*```$", "", raw_content)
            data = json.loads(raw_content)
            return {
                "model": "mradermacher/urdu-roman-urdu-sentiment-GGUF",
                "sentiment": data.get("sentiment", "neutral"),
                "score": data.get("score", 0.5)
            }
        except Exception as e:
            logger.error(f"GGUF Sentiment simulation error: {str(e)}")
            return {"model": "mradermacher/urdu-roman-urdu-sentiment-GGUF",
                    "sentiment": "neutral", "score": 0.5, "error": str(e)}

    def query_gguf_llama2(self, text: str, system_prompt: str, history: list):
        """Model 5: mradermacher/llama-2-7b-RomanUrduEng-tuned-GGUF
        We route to Groq's Llama models with a custom persona and instruction to simulate the
        Llama-2 RomanUrduEng tuned dialogue behavior.
        """
        if not self.groq_client:
            return {"error": "Groq client not available"}

        messages = [
            {
                "role": "system",
                "content": f"You are a concise English chat companion. Use pure English only. Never invent shared memories or past experiences. Keep each reply to one or two short sentences. {system_prompt}"
            }
        ]
        for msg in history:
            messages.append(msg)
        messages.append({"role": "user", "content": text})

        try:
            response = self.groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                max_tokens=250,
                temperature=0.75
            )
            return {"reply": enforce_chat_reply(response.choices[0].message.content.strip())}
        except Exception as e:
            logger.error(f"GGUF Llama2 simulation error: {str(e)}")
            return {"error": str(e)}

    def get_ensemble_sentiment(self, text: str):
        """Ensembles predictions from all 8 sentiment models (local, transformer, and simulated GGUF)."""
        results = []

        # 1. Tahamueed Sentiment
        results.append(self.analyze_sentiment_tahamueed23(text))
        # 2. CardiffNLP
        results.append(self.analyze_sentiment_cardiffnlp(text))
        # 3. DaniyalCreates
        results.append(self.analyze_sentiment_daniyalcreates(text))
        # 4. Khubaib01 Sentiment
        results.append(self.analyze_sentiment_khubaib01(text))
        # 5. Mahwizzzz Sentiment
        results.append(self.analyze_sentiment_mahwizzzz(text))
        # 6. DavidSchulte Sentiment
        results.append(self.analyze_sentiment_davidschulte(text))
        # 7. GGUF Sentiment
        results.append(self.query_gguf_sentiment(text))

        # Filter out errors
        valid_results = [r for r in results if "error" not in r]

        if not valid_results:
            return {"sentiment": "neutral", "score": 0.5, "breakdown": results}

        # Average the scores (positive = score, negative = 1 - score)
        scores = []
        for r in valid_results:
            score = r["score"]
            if r["sentiment"] == "negative":
                score = 1.0 - score
            scores.append(score)

        avg_score = sum(scores) / len(scores)

        final_sentiment = "neutral"
        if avg_score > 0.55:
            final_sentiment = "positive"
            final_score = avg_score
        elif avg_score < 0.45:
            final_sentiment = "negative"
            final_score = 1.0 - avg_score
        else:
            final_sentiment = "neutral"
            final_score = 0.5

        return {
            "sentiment": final_sentiment,
            "score": float(final_score),
            "breakdown": {r["model"]: {"sentiment": r["sentiment"], "score": r["score"]} for r in valid_results}
        }
