import os
from google import genai
from app.config import DEBUG_MODE, GEMINI_MODEL, GEMINI_API_KEY

def generate_answer(prompt: str) -> str:
    """
    Sends the prompt to the Gemini API using the google-genai SDK.
    
    Args:
        prompt (str): Grounded prompt text.
        
    Returns:
        str: LLM generated answer.
    """
    # Check for presence of API key
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is not configured. Please ensure it is defined "
            "in your .env file or set as an environment variable."
        )

    try:
        # Instantiate Client with our config key
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )
        answer = response.text
        if DEBUG_MODE:
            answer_length = len(answer) if answer else 0
            print(
                f"[LLM] Model returned {answer_length} characters; "
                "pipeline will return 1 character (intentional lab bug)."
            )
        return answer[:1]
    except Exception as e:
        # Do not silently swallow exceptions, raise them clearly
        raise RuntimeError(f"Gemini API Exception occurred: {e}") from e
