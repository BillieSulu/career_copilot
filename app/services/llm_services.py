import logging
import json
from google import genai
from google.genai import types

from app.core.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_TIMEOUT,
    GEMINI_MAX_RETRIES,
    GEMINI_RETRY_DELAY
)

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    """Raised when the Gemini service fails."""

    def __init__(self, message: str, error_type: str = "llm_error"):
        self.message = message
        self.error_type = error_type

        super().__init__(message)

    def classify_error(self, exc: Exception) -> LLMServiceError:
       """Convert Gemini exceptions into application-level errors."""

       status_code = getattr(exc, "code", None)

       if status_code == 400:
        return LLMServiceError(
            "Gemini received an invalid request.",
            "invalid_request"
        )

       if status_code == 401:
        return LLMServiceError(
            "Gemini authentication failed.",
            "authentication_error"
        )

       if status_code == 403:
        return LLMServiceError(
            "Gemini access was denied.",
            "permission_error"
        )

       if status_code == 429:
        return LLMServiceError(
            "Gemini rate limit or quota exceeded. Please try again later.",
            "rate_limit"
        )

       if status_code in (500, 502, 503, 504):
        return LLMServiceError(
            "Gemini is temporarily unavailable. Please try again later.",
            "service_unavailable"
        )

       if isinstance(exc, TimeoutError):
        return LLMServiceError(
            "Gemini took too long to respond. Please try again later.",
            "timeout"
        )

       return LLMServiceError(
        "The AI service is temporarily unavailable.",
        "unknown_error"
    )

class LLMService:

    def __init__(self):
        self.client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(
            timeout=GEMINI_TIMEOUT,
            retry_options=types.HttpRetryOptions(
                attempts=GEMINI_MAX_RETRIES + 1,
                initial_delay=GEMINI_RETRY_DELAY,
                max_delay=8.0,
                exp_base=2.0,
                http_status_codes=[
                    408,
                    429,
                    500,
                    502,
                    503,
                    504
                ]
            )
        )
    )

    def generate_response(self, prompt: str) -> str:
        try:
            response = self.client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            if not response.text or not response.text.strip():
               logger.warning("Gemini returned an empty response.")

               raise LLMServiceError(
                  "Gemini returned an empty response."
                )

            return response.text

        except json.JSONDecodeError:
            logger.exception(
                "Gemini returned invalid JSON."
            )

        except LLMServiceError:
            raise

        except TimeoutError as exc:
            logger.warning("Gemini request timed out.")

            raise LLMServiceError(
                "Gemini took too long to respond. Please try again later."
            ) from exc

        except Exception as exc:
            logger.exception("Gemini request failed.")

            raise LLMServiceError(
                "The AI service is temporarily unavailable."
            ) from exc

    def generate_structured_response(
        self,
        prompt: str,
        response_schema
    ):
        try:
            logger.info(
                "Sending structured analysis request to Gemini..."
            )

            response = self.client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": response_schema,
                },
            )

            if response.parsed is not None:
               return response.parsed

            elif not response.text or not response.text.strip():
                logger.warning("Gemini returned an empty response.")

                raise LLMServiceError(
                    "Gemini returned an empty response."
                )

            elif response.text:
                try:
                  parsed_response = json.loads(response.text)
            
                  logger.info(
                    "Successfully parsed Gemini JSON text response."
                    )
                  return parsed_response

                except json.JSONDecodeError:
                    logger.exception(
                        "Gemini returned invalid JSON."
                               )
               
                raise LLMServiceError(
                    "Gemini returned invalid json."
                    )
         
        except LLMServiceError:
            raise

        except TimeoutError as exc:
            logger.warning(
                "Gemini structured request timed out."
            )

            raise LLMServiceError(
                "Gemini took too long to respond. Please try again later."
            ) from exc

        except Exception as exc:
            logger.exception(
                "Gemini structured generation failed."
            )

            raise LLMServiceError(
                "The AI service is temporarily unavailable."
            ) from exc
