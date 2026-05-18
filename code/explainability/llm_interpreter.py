
#LLM module - uses ollama to generate human-readable explanations of SHAP results

import requests
import logging
import time
import re
from typing import List, Optional, Dict, Any

logger = logging.getLogger(__name__)


# prompt templates for LLM interpretation
RISK_INTERPRETATION_PROMPT = """ALERT: The text contains RISKY privacy information. Confidence: {confidence_pct}

DETECTED RISK SIGNALS (tokens that indicate privacy risk):
{top_signals}

Write exactly 2 sentences. Do NOT number them. Do NOT use bullets. Do NOT use lists.
First sentence: Identify what sensitive information types these tokens represent (e.g., personal name, location, identifier, etc.).
Second sentence: Explain why this combination of personal information is a privacy risk."""

SAFE_INTERPRETATION_PROMPT = """ASSESSMENT: The text is SAFE from privacy risks. Confidence: {confidence_pct}

ANALYZED TOKENS:
{top_signals}

Write exactly 2 sentences. Do NOT number them. Do NOT use bullets. Do NOT use lists.
First sentence: Identify what information is present in this text.
Second sentence: Explain why this information does NOT pose a privacy risk."""


class OllamaLLMInterpreter:
    #interprets SHAP results using Ollama LLM with retry logic and validation

    def __init__(
        self,
        model_name: str = "llama2",
        base_url: str = "http://localhost:11434",
        timeout: int = 30,
        max_retries: int = 2,
        temperature: float = 0.1
    ):
        self.model_name = model_name
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.temperature = temperature
        self.available = self._check_availability()

    def _check_availability(self) -> bool:
        """Check if Ollama is available and the model is loaded"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "").split(":")[0] for m in models]
                is_available = self.model_name in model_names
                if not is_available:
                    logger.info(f"Model '{self.model_name}' not found in Ollama. Available: {model_names}")
                return is_available
            return False
        except Exception as e:
            logger.info(f"Ollama not available: {e}")
            return False

    #Formats SHAP tokens into prioritized top signals and supporting factors for LLM prompt, with validation and filtering
    def _format_tokens_for_prompt(self, top_tokens: List, num_top: int = 3) -> tuple[str, str]:
        if not top_tokens:
            return "No significant signals detected.", ""

        # extract score for sorting (tokens already validated upstream)
        valid_tokens = []
        for token_item in top_tokens:
            if isinstance(token_item, dict):
                token = token_item.get('token', '')
                score = token_item.get('score', 0)
                direction = token_item.get('direction', 'unknown')
                valid_tokens.append((token, float(score), direction))

        if not valid_tokens:
            return "No valid signals detected.", ""

        # sort by score descending (already absolute from upstream)
        valid_tokens.sort(key=lambda x: x[1], reverse=True)

        # split into top and supporting
        top_tokens_list = valid_tokens[:num_top]
        supporting_tokens_list = valid_tokens[num_top:num_top+5]

        # format top signals with clearer signal type labels
        top_signals = "\n".join(
            f"  • '{token}' (strength: {score:.3f}) - {direction.upper()} SIGNAL"
            for token, score, direction in top_tokens_list
        )

        # format supporting signals
        supporting_signals = "\n".join(
            f"  • '{token}' (strength: {score:.3f}) - {direction.upper()} SIGNAL"
            for token, score, direction in supporting_tokens_list
        ) if supporting_tokens_list else "No additional supporting signals."

        return top_signals, supporting_signals

    # Calls Ollama API with exponential backoff retry logic, handles response parsing and error logging
    def _call_ollama_with_retry(self, prompt: str) -> Optional[str]:
        for attempt in range(self.max_retries + 1):
            try:
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model_name,
                        "prompt": prompt,
                        "stream": False,
                        "temperature": self.temperature,
                    },
                    timeout=self.timeout
                )

                if response.status_code == 200:
                    result = response.json()
                    text = result.get("response", "").strip()
                    # clean up any numbering or bullet points the LLM added
                    if text:
                        # remove patterns like "1.", "2.", "* ", etc.
                        text = re.sub(r'^[\d]+\.\s+', '', text, flags=re.MULTILINE)
                        text = re.sub(r'^\*\s+', '', text, flags=re.MULTILINE)
                        text = re.sub(r'^-\s+', '', text, flags=re.MULTILINE)
                        # Remove "Sure, here are..." or similar preambles
                        text = re.sub(r'^(Sure|Here).*?:\s*', '', text, flags=re.IGNORECASE)
                        # Fix contradictory language: replace confused terminology
                        text = re.sub(r'\bsafe strength\b', 'risk signal strength', text, flags=re.IGNORECASE)
                        text = re.sub(r'\bsafety level\b', 'risk level', text, flags=re.IGNORECASE)
                        text = re.sub(r'\brelatively.*?safe\b', 'notable', text, flags=re.IGNORECASE)
                        text = re.sub(r'Despite these.*?safe', 'Because of these risk', text, flags=re.IGNORECASE)
                        text = text.strip()
                    return text if text else None
                elif response.status_code == 500:
                    # server error, may retry
                    logger.warning(f"Ollama server error (attempt {attempt + 1}/{self.max_retries + 1}): {response.status_code}")
                    if attempt < self.max_retries:
                        wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                        time.sleep(wait_time)
                        continue
                    return None
                else:
                    logger.error(f"Ollama error: {response.status_code} - {response.text[:200]}")
                    return None

            except requests.Timeout:
                logger.warning(f"Ollama timeout (attempt {attempt + 1}/{self.max_retries + 1})")
                if attempt < self.max_retries:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                return None
            except Exception as e:
                logger.error(f"Error calling Ollama (attempt {attempt + 1}/{self.max_retries + 1}): {e}")
                if attempt < self.max_retries:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                return None

        return None

    # main method to interpret SHAP results into human-readable explanation using LLM, with input validation and formatting
    def interpret_shap_results(
        self,
        text: str,
        top_tokens: List,
        prediction: str,
        confidence: float
    ) -> Optional[str]:

        if not self.available:
            logger.debug("LLM interpreter not available, skipping interpretation")
            return None

        # Validate inputs
        if not text or not isinstance(text, str):
            logger.warning("Invalid text input for LLM interpretation")
            return None

        if confidence < 0 or confidence > 1:
            logger.warning(f"Invalid confidence value: {confidence}")
            confidence = max(0, min(1, confidence))

        if prediction.lower() not in ["risk", "safe"]:
            logger.warning(f"Invalid prediction value: {prediction}")
            return None

        # format tokens with prioritization
        top_signals, supporting_signals = self._format_tokens_for_prompt(top_tokens)

        # select appropriate prompt based on classification
        if prediction.lower() == "risk":
            prompt_template = RISK_INTERPRETATION_PROMPT
        else:
            prompt_template = SAFE_INTERPRETATION_PROMPT

        # build prompt with formatted content
        prompt = prompt_template.format(
            prediction_label=prediction.upper(),
            confidence_pct=f"{confidence * 100:.1f}%",
            top_signals=top_signals,
            supporting_signals=supporting_signals
        )

        # call LLM with retry logic
        return self._call_ollama_with_retry(prompt)


# global interpreter instance
_llm_interpreter: Optional[OllamaLLMInterpreter] = None

# accessor function to get the singleton LLM interpreter with lazy initialization and configuration options
def get_llm_interpreter(
    model_name: str = "llama2",
    base_url: str = "http://localhost:11434",
    timeout: int = 30,
    max_retries: int = 2,
    temperature: float = 0.1
) -> OllamaLLMInterpreter:
    global _llm_interpreter
    if _llm_interpreter is None:
        _llm_interpreter = OllamaLLMInterpreter(
            model_name=model_name,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            temperature=temperature
        )
    return _llm_interpreter
