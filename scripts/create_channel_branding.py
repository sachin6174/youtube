#!/usr/bin/env python3
"""Generate consistent ProgrammingVerse YouTube branding assets.

The script uses the project-local AI-generated background and deterministic
Pillow typography so all published text remains exact and readable.
"""

from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "channel"
BACKGROUND = ASSET_DIR / "programmingverse-banner-background.png"

FONT_REGULAR = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

NAVY = "#06152B"
NAVY_LIGHT = "#0B2343"
CYAN = "#18C7D9"
ORANGE = "#FF8A24"
WHITE = "#F7FAFC"
MUTED = "#B9C9D8"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size)


def cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Resize and center-crop an image to exactly cover a target size."""
    target_w, target_h = size
    ratio = max(target_w / image.width, target_h / image.height)
    resized = image.resize(
        (round(image.width * ratio), round(image.height * ratio)),
        Image.Resampling.LANCZOS,
    )
    left = (resized.width - target_w) // 2
    top = (resized.height - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def background(size: tuple[int, int], darken: float = 0.82) -> Image.Image:
    image = Image.open(BACKGROUND).convert("RGB")
    image = cover(image, size)
    image = ImageEnhance.Brightness(image).enhance(darken)
    return image.convert("RGBA")


def draw_code_mark(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    *,
    transparent: bool = False,
) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    x1, y1, x2, y2 = box
    width = x2 - x1
    radius = max(16, width // 7)
    fill = (6, 21, 43, 220 if transparent else 255)
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=CYAN, width=max(4, width // 45))

    mark_font = font(max(32, int(width * 0.34)), bold=True)
    mark = "</>"
    bounds = draw.textbbox((0, 0), mark, font=mark_font)
    text_w = bounds[2] - bounds[0]
    text_h = bounds[3] - bounds[1]
    tx = x1 + (width - text_w) / 2
    ty = y1 + (width - text_h) / 2 - bounds[1]
    draw.text((tx, ty), mark, font=mark_font, fill=WHITE)
    draw.line(
        (x1 + width * 0.68, y1 + width * 0.76, x1 + width * 0.82, y1 + width * 0.76),
        fill=ORANGE,
        width=max(5, width // 35),
    )


def add_soft_panel(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    radius: int,
    alpha: int,
) -> None:
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    draw.rounded_rectangle(box, radius=radius, fill=(2, 12, 26, alpha))
    overlay = overlay.filter(ImageFilter.GaussianBlur(5))
    canvas.alpha_composite(overlay)


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True)


def create_banner() -> Path:
    """Create the 2560x1440 channel banner with text inside the safe area."""
    size = (2560, 1440)
    canvas = background(size, darken=0.90)
    add_soft_panel(canvas, (485, 500, 2075, 950), radius=56, alpha=118)

    draw_code_mark(canvas, (545, 586, 795, 836))
    draw = ImageDraw.Draw(canvas)
    draw.text((850, 548), "ProgrammingVerse", font=font(132, bold=True), fill=WHITE)
    draw.text(
        (854, 704),
        "iOS  •  Swift  •  Mobile System Design",
        font=font(49, bold=True),
        fill=CYAN,
    )
    draw.text(
        (856, 788),
        "Practical engineering tutorials in English + Hindi",
        font=font(37),
        fill=MUTED,
    )
    draw.rounded_rectangle((856, 858, 1170, 912), radius=24, fill=ORANGE)
    draw.text((895, 866), "NEW VIDEOS WEEKLY", font=font(25, bold=True), fill=NAVY)

    output = ASSET_DIR / "programmingverse-channel-banner.png"
    save_png(canvas, output)
    return output


def create_profile() -> Path:
    size = (1024, 1024)
    canvas = background(size, darken=0.76)
    veil = Image.new("RGBA", size, (6, 21, 43, 90))
    canvas.alpha_composite(veil)
    draw_code_mark(canvas, (174, 174, 850, 850))
    output = ASSET_DIR / "programmingverse-profile-picture.png"
    save_png(canvas, output)
    return output


def create_watermark() -> Path:
    size = (150, 150)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_code_mark(canvas, (4, 4, 146, 146), transparent=True)
    output = ASSET_DIR / "programmingverse-video-watermark.png"
    save_png(canvas, output)
    return output


def wrap_topic(draw: ImageDraw.ImageDraw, text: str, max_width: int, topic_font: ImageFont.FreeTypeFont) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join([*current, word])
        bounds = draw.textbbox((0, 0), candidate, font=topic_font)
        if current and bounds[2] - bounds[0] > max_width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines[:3]


def draw_architecture_motif(canvas: Image.Image, origin: tuple[int, int]) -> None:
    draw = ImageDraw.Draw(canvas, "RGBA")
    ox, oy = origin
    nodes = [
        (ox, oy),
        (ox + 300, oy - 190),
        (ox + 300, oy + 190),
        (ox + 640, oy - 300),
        (ox + 640, oy),
        (ox + 640, oy + 300),
    ]
    edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 4), (2, 5)]
    for first, second in edges:
        draw.line((*nodes[first], *nodes[second]), fill=(24, 199, 217, 150), width=16)
    for index, (x, y) in enumerate(nodes):
        color = ORANGE if index in {0, 4} else CYAN
        draw.rounded_rectangle((x - 62, y - 52, x + 62, y + 52), radius=22, fill=NAVY_LIGHT, outline=color, width=12)


def create_thumbnail(topic: str, chapter: int, language: str, slug: str) -> Path:
    output = ASSET_DIR / "thumbnails" / f"{slug}-{language.lower()}.png"
    if output.exists():
        return output

    size = (3840, 2160)
    canvas = background(size, darken=0.76)
    canvas.alpha_composite(Image.new("RGBA", size, (0, 5, 15, 78)))
    add_soft_panel(canvas, (190, 180, 3650, 1980), radius=72, alpha=100)
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw_code_mark(canvas, (240, 210, 500, 470))
    draw.text((560, 250), "PROGRAMMINGVERSE", font=font(76, bold=True), fill=WHITE)
    draw.text((560, 350), "MOBILE ENGINEERING", font=font(38, bold=True), fill=CYAN)

    topic_font = font(244, bold=True)
    lines = wrap_topic(draw, topic.upper(), 2280, topic_font)
    start_y = 690 - max(0, len(lines) - 2) * 100
    for index, line in enumerate(lines):
        y = start_y + index * 285
        draw.text((250, y + 12), line, font=topic_font, fill=(0, 0, 0, 130))
        draw.text((230, y), line, font=topic_font, fill=WHITE)

    pill_width = 500 if language == "ENGLISH" else 410
    draw.rounded_rectangle((250, 1700, 250 + pill_width, 1870), radius=76, fill=ORANGE)
    draw.text((305, 1735), language, font=font(76, bold=True), fill=NAVY)
    draw.text((820, 1747), f"CHAPTER {chapter}", font=font(68, bold=True), fill=MUTED)

    draw_architecture_motif(canvas, (2780, 1120))

    save_png(canvas, output)
    return output


def create_series_thumbnails() -> Iterable[Path]:
    topics = [
        (1, "Mobile System Design Interview", "mobile-system-design-interview"),
        (2, "Mobile Design Career Ladder", "mobile-design-career-ladder"),
        (3, "System Design Mindset", "system-design-mindset"),
        (4, "System Design Framework", "system-design-framework"),
        (5, "System Design Interview", "system-design-interview"),
        (6, "45-Minute Design Blueprint", "system-design-blueprint"),
        (7, "News Feed System Design", "news-feed-system-design"),
        (8, "Multi-Data Center Architecture", "multi-data-center-architecture"),
        (9, "Message Queues", "message-queues"),
        (10, "Modern Observability", "modern-observability"),
        (11, "Database Sharding", "database-sharding"),
        (12, "Internet-Scale Architecture", "internet-scale-architecture"),
        (13, "System Design Estimation", "back-of-envelope-estimation"),
    ]
    for chapter, topic, slug in topics:
        for language in ("ENGLISH", "HINDI"):
            yield create_thumbnail(topic, chapter, language, slug)


def create_hindi_ios_thumbnail(topic: str, slug: str) -> Path:
    """Create a concise Hindi iOS playlist thumbnail with exact readable text."""
    output = ASSET_DIR / "thumbnails" / "hindi-ios" / f"{slug}.png"
    size = (3840, 2160)
    canvas = background(size, darken=0.76)
    canvas.alpha_composite(Image.new("RGBA", size, (0, 5, 15, 78)))
    add_soft_panel(canvas, (190, 180, 3650, 1980), radius=72, alpha=100)
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw_code_mark(canvas, (240, 210, 500, 470))
    draw.text((560, 250), "PROGRAMMINGVERSE", font=font(76, bold=True), fill=WHITE)
    draw.text((560, 350), "iOS INTERVIEW PREP", font=font(38, bold=True), fill=CYAN)

    topic_font = font(226, bold=True)
    lines = wrap_topic(draw, topic.upper(), 2280, topic_font)
    start_y = 700 - max(0, len(lines) - 2) * 95
    for index, line in enumerate(lines):
        y = start_y + index * 270
        draw.text((250, y + 12), line, font=topic_font, fill=(0, 0, 0, 130))
        draw.text((230, y), line, font=topic_font, fill=WHITE)

    draw.rounded_rectangle((250, 1700, 705, 1870), radius=76, fill=ORANGE)
    draw.text((308, 1735), "HINDI", font=font(76, bold=True), fill=NAVY)
    draw.text((790, 1747), "SWIFT + iOS", font=font(68, bold=True), fill=MUTED)
    draw_architecture_motif(canvas, (2780, 1120))
    save_png(canvas, output)
    return output


def create_hindi_ios_playlist_thumbnails() -> Iterable[Path]:
    topics = [
        ("iOS BASICS", "ios-basics"),
        ("SWIFT LANGUAGE", "swift-language"),
        ("OOPS IN SWIFT", "oops-swift"),
        ("UIKIT", "uikit"),
        ("SWIFTUI", "swiftui"),
        ("iOS DATA STORAGE", "data-storage"),
        ("iOS NETWORKING", "networking"),
        ("SWIFT CONCURRENCY", "concurrency"),
        ("iOS ARCHITECTURE", "architecture"),
        ("DEPENDENCY MANAGEMENT", "dependency-management"),
        ("MEMORY + PERFORMANCE", "memory-performance"),
        ("iOS TESTING", "ios-testing"),
        ("ADVANCED iOS", "advanced-ios"),
        ("iOS SECURITY", "ios-security"),
        ("APPLE ECOSYSTEM", "apple-ecosystem"),
        ("iOS DEVOPS + CI/CD", "ios-devops"),
        ("iOS INTERVIEW Q&A", "ios-interview-questions"),
    ]
    for topic, slug in topics:
        yield create_hindi_ios_thumbnail(topic, slug)


def create_english_ios_thumbnail(topic: str, slug: str) -> Path:
    """Create a matching, readable thumbnail for the English iOS playlist."""
    output = ASSET_DIR / "thumbnails" / "english-ios" / f"{slug}.png"
    size = (3840, 2160)
    canvas = background(size, darken=0.76)
    canvas.alpha_composite(Image.new("RGBA", size, (0, 5, 15, 78)))
    add_soft_panel(canvas, (190, 180, 3650, 1980), radius=72, alpha=100)
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw_code_mark(canvas, (240, 210, 500, 470))
    draw.text((560, 250), "PROGRAMMINGVERSE", font=font(76, bold=True), fill=WHITE)
    draw.text((560, 350), "iOS INTERVIEW PREP", font=font(38, bold=True), fill=CYAN)

    topic_font = font(226, bold=True)
    lines = wrap_topic(draw, topic.upper(), 2280, topic_font)
    start_y = 700 - max(0, len(lines) - 2) * 95
    for index, line in enumerate(lines):
        y = start_y + index * 270
        draw.text((250, y + 12), line, font=topic_font, fill=(0, 0, 0, 130))
        draw.text((230, y), line, font=topic_font, fill=WHITE)

    draw.rounded_rectangle((250, 1700, 835, 1870), radius=76, fill=ORANGE)
    draw.text((308, 1735), "ENGLISH", font=font(76, bold=True), fill=NAVY)
    draw.text((920, 1747), "SWIFT + iOS", font=font(68, bold=True), fill=MUTED)
    draw_architecture_motif(canvas, (2780, 1120))
    save_png(canvas, output)
    return output


def create_english_ios_playlist_thumbnails() -> Iterable[Path]:
    topics = [
        ("iOS BASICS", "ios-basics"),
        ("SWIFT LANGUAGE", "swift-language"),
        ("OOPS IN SWIFT", "oops-swift"),
        ("UIKIT", "uikit"),
        ("SWIFTUI", "swiftui"),
        ("iOS DATA STORAGE", "data-storage"),
        ("iOS NETWORKING", "networking"),
        ("SWIFT CONCURRENCY", "concurrency"),
        ("iOS ARCHITECTURE", "architecture"),
        ("DEPENDENCY MANAGEMENT", "dependency-management"),
        ("MEMORY + PERFORMANCE", "memory-performance"),
        ("iOS TESTING", "ios-testing"),
        ("ADVANCED iOS", "advanced-ios"),
        ("iOS SECURITY", "ios-security"),
        ("APPLE ECOSYSTEM", "apple-ecosystem"),
        ("iOS DEVOPS + CI/CD", "ios-devops"),
        ("iOS INTERVIEW Q&A", "ios-interview-questions"),
    ]
    for topic, slug in topics:
        yield create_english_ios_thumbnail(topic, slug)


def main() -> None:
    if not BACKGROUND.exists():
        raise SystemExit(f"Missing background: {BACKGROUND}")

    outputs = [
        create_banner(),
        create_profile(),
        create_watermark(),
        *create_series_thumbnails(),
        *create_hindi_ios_playlist_thumbnails(),
        *create_english_ios_playlist_thumbnails(),
    ]
    for output in outputs:
        print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
