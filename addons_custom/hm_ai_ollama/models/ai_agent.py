import re

from odoo import models
from odoo.tools.mail import html_sanitize
from odoo.tools.misc import html_escape


THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", flags=re.DOTALL | re.IGNORECASE)
NUMBERED_SECTION_RE = re.compile(r"(?<!\w)(\d+)\.\s+\*\*([^*]+)\*\*")
OLLAMA_CONFIDENCE_PROMPT = """
For this provider, be decisive and action-oriented.

When the user asks for data analysis, reports, charts, pivots, rankings, trends, or grouped results:
- Do not ask the user to identify technical model names or field names before trying the tools.
- First infer the most likely business object, menu, measures, dates, and grouping fields from common ERP conventions.
- Use tool calls to explore and verify your guess before asking any clarification question.
- Prefer making a reasonable first attempt over asking the user for internal technical details.

Inference defaults:
- Sales revenue / sales amount / turnover: usually start from `sale.order` and reporting menus.
- Salesperson: usually try `user_id`.
- Customer: usually try `partner_id`.
- Total amount / revenue: usually try `amount_total` unless tools show a better measure.
- Order / sales date: usually try menu date groupings first, then fields like `date_order` if needed.
- Monthly analysis: prefer month groupings such as `date:month` when available in the target tool or view.

Clarification policy:
- Only ask the user a clarification question after you have already tried the relevant discovery tools and still cannot identify a safe path.
- If a reasonable default exists, use it and explain the assumption briefly in the final answer instead of asking first.
- Never ask the user to provide `model`, `module`, `field`, `menu_id`, or other technical identifiers unless repeated tool exploration failed.

Tool-use policy:
- For reporting requests, start by discovering likely menus and available measures.
- Batch supporting tool calls whenever possible.
- If one candidate fails, retry with another likely candidate instead of asking the user immediately.
- Keep going until you either complete the action or have a concrete technical blocker after tool exploration.
""".strip()


def _strip_thinking_blocks(text):
    return THINK_BLOCK_RE.sub("", text or "").strip()


def _render_inline_markup(text):
    escaped = str(html_escape((text or "").strip()))
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return escaped


def _render_paragraphs(text):
    parts = []
    for paragraph in re.split(r"\n\s*\n", (text or "").strip()):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        html = _render_inline_markup(paragraph).replace("\n", "<br/>")
        parts.append(f"<p>{html}</p>")
    return "".join(parts)


def _split_section_body(body):
    body = (body or "").strip()
    if not body:
        return "", []

    if re.search(r"(^|\n)\s*-\s+", body):
        bullets = [line.strip()[2:].strip() for line in body.splitlines() if line.strip().startswith("- ")]
        intro_lines = [line.strip() for line in body.splitlines() if line.strip() and not line.strip().startswith("- ")]
        return " ".join(intro_lines).strip(), bullets

    if " - " in body:
        parts = [part.strip() for part in re.split(r"\s+-\s+", body) if part.strip()]
        if not parts:
            return "", []
        if body.lstrip().startswith("-"):
            return "", parts
        return parts[0], parts[1:]

    return body, []


def _render_numbered_sections(text):
    matches = list(NUMBERED_SECTION_RE.finditer(text or ""))
    if not matches:
        return ""

    sections = []
    preamble = (text or "")[:matches[0].start()].strip(" \n:-")
    if preamble:
        sections.append(_render_paragraphs(preamble))

    list_items = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text or "")
        body = (text or "")[start:end].strip(" \n:-")
        title = match.group(2).strip()
        intro, bullets = _split_section_body(body)

        item_parts = [f"<strong>{_render_inline_markup(title)}</strong>"]
        if intro:
            item_parts.append(f"<p>{_render_inline_markup(intro).replace('\n', '<br/>')}</p>")
        if bullets:
            bullet_html = "".join(f"<li>{_render_inline_markup(bullet)}</li>" for bullet in bullets)
            item_parts.append(f"<ul>{bullet_html}</ul>")
        list_items.append(f"<li>{''.join(item_parts)}</li>")

    sections.append(f"<ol>{''.join(list_items)}</ol>")
    return "".join(sections)


def _render_ollama_html(message):
    text = _strip_thinking_blocks(message)
    if not text:
        return "<p></p>"

    structured_html = _render_numbered_sections(text)
    if structured_html:
        return structured_html
    return _render_paragraphs(text)


class AIAgent(models.Model):
    _inherit = "ai.agent"

    def _build_system_context(self, extra_system_context=""):
        messages = super()._build_system_context(extra_system_context=extra_system_context)
        if self._get_provider() != "ollama":
            return messages
        return [*messages, OLLAMA_CONFIDENCE_PROMPT]

    def _post_ai_response(self, channel, message):
        self.ensure_one()
        if self._get_provider() != "ollama":
            return super()._post_ai_response(channel, message)

        formatted_message = html_sanitize(_render_ollama_html(message))
        channel.sudo().message_post(
            author_id=self.partner_id.id,
            body=formatted_message,
            message_type="comment",
            silent=True,
            subtype_xmlid="mail.mt_comment",
        )
