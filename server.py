"""MCP server that generates slides using Gemini 2.5 Flash Image (NANOBANANA PRO) and python-pptx."""

from __future__ import annotations

import base64
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types
from mcp.server.fastmcp import FastMCP
from pptx import Presentation
from pptx.util import Inches, Pt

mcp = FastMCP("nanobanana-slides")

IMAGE_MODEL = os.environ.get("NANOBANANA_MODEL", "gemini-2.5-flash-image")
OUTPUT_DIR = Path(os.environ.get("SLIDE_OUTPUT_DIR", "./out")).resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    return genai.Client(api_key=api_key)


def _generate_image_bytes(prompt: str, style: str | None) -> bytes:
    full_prompt = f"{prompt}\n\nStyle: {style}" if style else prompt
    response = _client().models.generate_content(
        model=IMAGE_MODEL,
        contents=full_prompt,
        config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
    )
    for part in response.candidates[0].content.parts:
        if getattr(part, "inline_data", None) and part.inline_data.data:
            data = part.inline_data.data
            return data if isinstance(data, bytes) else base64.b64decode(data)
    raise RuntimeError("Gemini did not return image data")


@dataclass
class SlideSpec:
    title: str
    bullets: list[str]
    image_prompt: str | None = None
    image_style: str | None = None


def _add_slide(prs: Presentation, spec: SlideSpec) -> None:
    layout = prs.slide_layouts[5]
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = spec.title

    left = Inches(0.5)
    top = Inches(1.5)
    width = Inches(5.5)
    height = Inches(5.0)
    text_box = slide.shapes.add_textbox(left, top, width, height)
    tf = text_box.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(spec.bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {bullet}"
        p.font.size = Pt(18)

    if spec.image_prompt:
        image_bytes = _generate_image_bytes(spec.image_prompt, spec.image_style)
        image_path = OUTPUT_DIR / f"slide_img_{abs(hash(spec.image_prompt))}.png"
        image_path.write_bytes(image_bytes)
        slide.shapes.add_picture(
            str(image_path),
            Inches(6.2),
            Inches(1.5),
            width=Inches(3.5),
            height=Inches(3.5),
        )


@mcp.tool()
def generate_slide_image(prompt: str, style: str | None = None, filename: str | None = None) -> dict[str, Any]:
    """Generate a single image via NANOBANANA PRO and save it to disk."""
    data = _generate_image_bytes(prompt, style)
    name = filename or f"image_{abs(hash(prompt))}.png"
    path = OUTPUT_DIR / name
    path.write_bytes(data)
    return {"path": str(path), "bytes": len(data)}


@mcp.tool()
def create_slide(
    title: str,
    bullets: list[str],
    image_prompt: str | None = None,
    image_style: str | None = None,
    filename: str = "slide.pptx",
) -> dict[str, Any]:
    """Create a single-slide .pptx with optional NANOBANANA PRO image."""
    prs = Presentation()
    _add_slide(prs, SlideSpec(title, bullets, image_prompt, image_style))
    path = OUTPUT_DIR / filename
    prs.save(str(path))
    return {"path": str(path), "slide_count": 1}


@mcp.tool()
def build_deck(outline: list[dict[str, Any]], filename: str = "deck.pptx") -> dict[str, Any]:
    """Build a multi-slide deck from an outline.

    Each outline item: {title, bullets, image_prompt?, image_style?}.
    """
    prs = Presentation()
    for item in outline:
        spec = SlideSpec(
            title=item["title"],
            bullets=item.get("bullets", []),
            image_prompt=item.get("image_prompt"),
            image_style=item.get("image_style"),
        )
        _add_slide(prs, spec)
    path = OUTPUT_DIR / filename
    prs.save(str(path))
    return {"path": str(path), "slide_count": len(outline)}


if __name__ == "__main__":
    mcp.run()
