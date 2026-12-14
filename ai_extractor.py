
import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY missing. Please add it to your .env file."
    )

# Gemini client
client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            attempts=2,
            initial_delay=0.5,
            max_delay=2,
            exp_base=2,
            jitter=0.5,
            http_status_codes=[408, 429, 500, 502, 503, 504]
        )
    )
)

# Use the low-latency document extraction model first.
MODEL_NAME = "gemini-3.5-flash-lite"
FALLBACK_MODEL_NAME = "gemini-3.8-flash"
TRANSIENT_ERROR_CODES = {408, 429, 500, 502, 503, 504}


def extract_invoice_data(file_bytes, mime_type):
    """
    Extract invoice information from an image or PDF
    using Gemini AI.
    """

    prompt = """
    You are an expert invoice data extraction assistant.

    Carefully analyze the uploaded invoice or receipt.

    Extract these fields:

    1. vendor_name
    2. invoice_number
    3. invoice_date
    4. due_date
    5. currency
    6. subtotal
    7. tax_amount
    8. total_amount
    9. payment_status
    10. line_items

    Each line item must contain:
    - description
    - quantity
    - unit_price
    - amount

    Rules:
    - Return ONLY valid JSON.
    - Do not guess missing information.
    - If a field is missing, return null.
    - Use numeric values for monetary amounts.
    - If currency is not visible, return null.
    - Preserve invoice numbers exactly as shown.
    - Use ISO date format YYYY-MM-DD when possible.
    - Extract all visible line items.
    - If tax is not specified, return null.
    - payment_status should be "Paid", "Unpaid",
      "Partially Paid", or null.

    Return JSON in this format:

    {
        "vendor_name": null,
        "invoice_number": null,
        "invoice_date": null,
        "due_date": null,
        "currency": null,
        "subtotal": null,
        "tax_amount": null,
        "total_amount": null,
        "payment_status": null,
        "line_items": [
            {
                "description": "",
                "quantity": null,
                "unit_price": null,
                "amount": null
            }
        ]
    }
    """

    request_contents = [
        types.Part.from_bytes(
            data=file_bytes,
            mime_type=mime_type
        ),
        prompt
    ]
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        thinking_config=types.ThinkingConfig(
            thinking_level=types.ThinkingLevel.LOW
        )
    )

    try:
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=request_contents,
                config=config
            )
        except errors.APIError as primary_error:
            if primary_error.code not in TRANSIENT_ERROR_CODES:
                raise

            try:
                response = client.models.generate_content(
                    model=FALLBACK_MODEL_NAME,
                    contents=request_contents,
                    config=config
                )
            except Exception as fallback_error:
                raise RuntimeError(
                    f"Gemini model '{MODEL_NAME}' returned HTTP "
                    f"{primary_error.code}; backup model "
                    f"'{FALLBACK_MODEL_NAME}' also failed: "
                    f"{fallback_error}. Please wait and try again."
                ) from fallback_error

        result = json.loads(response.text)

        return result

    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini returned invalid JSON. Please try again."
        ) from error

    except Exception as error:
        raise RuntimeError(
            f"Invoice AI extraction failed: {error}"
        ) from error
