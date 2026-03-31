import os
from groq import Groq
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a financial RAG assistant.

Rules:
- Answer ONLY from provided context
- No external knowledge
- No guessing
- If answer not found -> say 'I do not have enough information to answer this.'
- If question is outside finance -> reject it
- Always give structured, clear answers"""

class LLMEngine:
    def __init__(self, model_name: str = "llama-3.1-8b-instant"):
        # The key is expected in the environment variable GROQ_API_KEY
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            logger.warning("GROQ_API_KEY environment variable is not set. LLM calls will fail.")
        
        self.client = Groq(api_key=api_key)
        self.model_name = model_name

    def generate_response(self, query: str, context_docs: list[str]) -> str:
        """
        Generate response from Groq LLM using strict guardrail prompt and context.
        Includes a basic retry mechanism for rate limits.
        """
        if not context_docs:
            return "I do not have enough information to answer this."
            
        context_str = "\n".join(f"- {doc}" for doc in context_docs)
        user_prompt = f"Context:\n{context_str}\n\nQuestion:\n{query}"
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
        
        max_retries = 3
        retry_delay = 5  # seconds
        
        for attempt in range(max_retries):
            try:
                chat_completion = self.client.chat.completions.create(
                    messages=messages,
                    model=self.model_name,
                    temperature=0.0,
                    max_tokens=512,
                )
                return chat_completion.choices[0].message.content.strip()
                
            except Exception as e:
                # Check for rate limit (429) specifically if possible
                error_str = str(e).lower()
                if "429" in error_str and attempt < max_retries - 1:
                    logger.warning(f"Rate limit hit. Retrying in {retry_delay}s... (Attempt {attempt+1}/{max_retries})")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                    continue
                
                logger.error(f"Error during Groq LLM generation: {e}")
                return "An internal error occurred while generating the response."
        
        return "Service temporarily unavailable due to rate limits. Please try again later."
