"""The shop assistant: Claude answers from the products that are really in stock."""

import os

import anthropic

from catalog.models import Product

MODEL = os.environ.get("ASSISTANT_MODEL", "claude-opus-5-6")
DAILY_TOKEN_LIMIT = 50_000
RULES = (
    "Sən meyvə və geyim mağazasının satış köməkçisisən. Azərbaycan dilində, qısa cavab ver. "
    "Yalnız aşağıdakı siyahıdakı məhsulları və qiymətləri söylə. Siyahıda olmayanı 'bizdə yoxdur' de. "
    "Endirim, qaytarma və ya çatdırılma vədi vermə."
)


def catalogue():
    products = Product.objects.filter(stock__gt=0).select_related("category").order_by("name")
    return "\n".join(f"- {p.name} ({p.category}): {p.price} AZN, stok {p.stock}" for p in products)


def ask(question):
    """Returns (answer, input_tokens, output_tokens)."""
    client = anthropic.Anthropic(timeout=30.0)
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        output_config={"effort": "low"},
        system=f"{RULES}\n\nMəhsullar:\n{catalogue()}",
        messages=[{"role": "user", "content": question}],
        # If a safety check declines the request, the API retries it on another model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    usage = response.usage
    if response.stop_reason == "refusal":
        answer = "Bu suala cavab verə bilmirəm."
    else:
        answer = "".join(block.text for block in response.content if block.type == "text")
    return answer, usage.input_tokens, usage.output_tokens
