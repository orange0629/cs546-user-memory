"""Build the 5-minute CS546 Group 24 presentation (python-pptx). Run: python build_deck.py"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION

INK, TEAL, CORAL, AMBER = "13293D", "1B998B", "E4572E", "F3A712"
MUTED, LINE, TINT, WHITE, TEXT = "5B6770", "D5DEE3", "EEF3F5", "FFFFFF", "1E2A33"
HEAD, BODY = "Cambria", "Calibri"
rgb = lambda h: RGBColor.from_string(h)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def bg(slide, color):
    f = slide.background.fill; f.solid(); f.fore_color.rgb = rgb(color)


def text(slide, x, y, w, h, runs, size=16, color=TEXT, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, italic=False, spacing=None, name=None):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, {opts})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: tb.name = name
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing: p.space_after = Pt(spacing)
        segs = para if isinstance(para, list) else [(para, {})]
        for seg, o in segs:
            r = p.add_run(); r.text = seg
            f = r.font; f.name = o.get("font", font); f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold); f.italic = o.get("italic", italic); f.color.rgb = rgb(o.get("color", color))
    return tb


def box(slide, x, y, w, h, fill=TINT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: s.name = name
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(1)
    else: s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = radius
    return s


def arrow(slide, x1, y1, x2, y2, color=MUTED, width=2):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    from lxml import etree
    tail = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    tail.set("type", "triangle"); tail.set("w", "med"); tail.set("len", "med")
    return c


def title(slide, t, sub=None, dark=False):
    text(slide, 0.6, 0.45, 12.1, 0.9, t, size=32, font=HEAD, bold=True, color=WHITE if dark else INK, name="Title")
    if sub: text(slide, 0.6, 1.3, 12.1, 0.5, sub, size=16, color="C9D6DE" if dark else MUTED, name="Subtitle")


def footer(slide, n, dark=False):
    text(slide, 0.6, 7.0, 8, 0.3, "CS546 · Group 24 · Understanding Users from Real Conversations", size=10,
         color="8FA3B0" if dark else "8A979F")
    text(slide, 12.2, 7.0, 0.55, 0.3, str(n), size=10, color="8FA3B0" if dark else "8A979F", align=PP_ALIGN.RIGHT)


def pill(slide, x, y, w, label, color):
    s = box(slide, x, y, w, 0.34, fill=color, radius=0.5)
    tf = s.text_frame; tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label; r.font.size = Pt(12); r.font.bold = True; r.font.name = BODY; r.font.color.rgb = rgb(WHITE)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return s


def style_chart(ch, colors, maxv=None, pct=True, size=12):
    ch.has_legend = False; ch.has_title = False
    ch.font.name = BODY; ch.font.size = Pt(size); ch.font.color.rgb = rgb(TEXT)
    plot = ch.plots[0]; plot.gap_width = 55; plot.has_data_labels = True
    dl = plot.data_labels; dl.font.size = Pt(size); dl.font.bold = True; dl.font.color.rgb = rgb(TEXT)
    dl.number_format = '0%' if pct else '0.00'; dl.number_format_is_linked = False; dl.position = XL_LABEL_POSITION.OUTSIDE_END
    va = ch.value_axis; va.visible = False; va.has_major_gridlines = False
    if maxv: va.maximum_scale = maxv
    va.minimum_scale = 0
    ca = ch.category_axis; ca.format.line.color.rgb = rgb(LINE); ca.tick_labels.font.size = Pt(size); ca.tick_labels.font.color.rgb = rgb(TEXT)
    ca.has_major_gridlines = False
    for i, pt in enumerate(plot.series[0].points):
        pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(colors[i % len(colors)])


# ───────────────────────── 1. Title ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, INK)
text(s, 0.8, 1.7, 11.5, 0.5, "CS546 PROJECT · GROUP 24", size=14, color=AMBER, bold=True)
text(s, 0.8, 2.2, 11.5, 1.6, "Understanding Users from Real Conversations", size=46, font=HEAD, bold=True, color=WHITE)
text(s, 0.8, 3.75, 11.0, 0.9, "What LLM memory systems get wrong about real users, and what they lose", size=22, color="C9D6DE")
text(s, 0.8, 6.35, 11.5, 0.4, "Agam Goyal · Lechen Zhang · Michelle Huang · Yijun Liu · Yuchen Wu", size=16, color=WHITE)
s.notes_slide.notes_text_frame.text = ("Hi, we are Group 24. Our project asks a simple question: when an AI assistant 'remembers' you, "
    "what does that memory actually get right, and what does it lose?")

# ───────────────────────── 2. Problem ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Assistants remember you through a few lines of memory")
steps = [("Your chats", "thousands of words", "21415A"), ("Extractor", "", MUTED), ("Memory", "~70 words", TEAL), ("Every later answer", "", INK)]
for i, (a, b, c) in enumerate(steps):
    x = 0.6 + i * 3.15
    box(s, x, 1.75, 2.7, 1.1, fill=c)
    text(s, x + 0.2, 1.75, 2.3, 1.1, [[(a, {"bold": True, "size": 20})]] + ([[(b, {"size": 14, "color": "DCE6EB"})]] if b else []),
         color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    if i < 3: arrow(s, x + 2.72, 2.3, x + 3.13, 2.3)
box(s, 0.6, 3.35, 12.1, 2.6, fill=TINT)
text(s, 1.0, 3.6, 11.3, 2.2, [
    [("“Shorten this email to my landlord, he hates long messages.”", {"size": 22})],
    [("↓", {"size": 22, "color": MUTED})],
    [("Memory: “The user prefers short answers.”", {"size": 24, "bold": True, "color": CORAL})],
    [("→ wrong for every later request that needs depth", {"size": 18, "italic": True, "color": MUTED})]], spacing=4)
text(s, 0.6, 6.2, 12.1, 0.5, [[("Evaluation today is mostly on synthetic users. ", {"bold": True}), ("Real users are messier.", {})]], size=18, color=INK)
footer(s, 2)
s.notes_slide.notes_text_frame.text = ("Memory features compress your chats into a few notes, before they know your next request. "
    "One over-general note, like 'prefers short answers', steers every later answer. And we mostly evaluate this on synthetic users.")

# ───────────────────────── 3. Prior work ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Earlier benchmarks plant the answer")
cols = [("Synthetic users", "LoCoMo · PersonaMem · CUPID", "persona written first, chat generated from it", CORAL),
        ("Real chats, filtered", "AlpsBench", "keeps only what an extractor already found", AMBER),
        ("Ours", "real WildChat users", "human-checked memories + what extraction loses", TEAL)]
for i, (h, who, d, c) in enumerate(cols):
    x = 0.6 + i * 4.1
    box(s, x, 1.9, 3.8, 4.3, fill=TINT)
    pill(s, x + 0.3, 2.2, 3.2, h, c)
    text(s, x + 0.3, 2.9, 3.2, 1.0, who, size=20, bold=True, color=INK)
    text(s, x + 0.3, 4.0, 3.2, 1.8, d, size=18, color=TEXT)
footer(s, 3)
s.notes_slide.notes_text_frame.text = ("Most benchmarks write the persona first and generate the chat from it, so the answer is planted. "
    "AlpsBench uses real chats but keeps only what an extractor already found. We use real users and check the memories with people.")

# ───────────────────────── 4. Approach ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Our approach")
box(s, 0.6, 2.5, 2.9, 1.4, fill="21415A"); text(s, 0.6, 2.5, 2.9, 1.4, "Real WildChat users", size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
box(s, 4.0, 2.5, 2.9, 1.4, fill=MUTED); text(s, 4.0, 2.5, 2.9, 1.4, "Existing memory extractor", size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 3.52, 3.2, 3.98, 3.2); arrow(s, 6.92, 2.95, 7.5, 2.35); arrow(s, 6.92, 3.45, 7.5, 4.35)
box(s, 7.55, 1.7, 5.15, 1.5, fill=TINT); pill(s, 7.85, 1.95, 1.5, "A · Audit", TEAL)
text(s, 7.85, 2.45, 4.7, 0.6, "People keep / edit / drop each memory", size=18)
box(s, 7.55, 3.7, 5.15, 1.5, fill=TINT); pill(s, 7.85, 3.95, 2.0, "B · Stress test", CORAL)
text(s, 7.85, 4.45, 4.7, 0.6, "Does the memory keep what a later request needs?", size=18)
text(s, 0.6, 5.8, 12.1, 0.6, [[("Why: ", {"bold": True, "color": INK}), ("memory is written before anyone knows the next question.", {})]], size=20)
footer(s, 4)
s.notes_slide.notes_text_frame.text = ("We run an existing extractor on real WildChat users. A: people audit each memory. "
    "B: we test whether the memory keeps what a later request needs, because memory is written before anyone knows the next question.")

# ───────────────────────── 5. Setup ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Setup: one request, three versions of the assistant")
box(s, 0.6, 3.05, 2.6, 1.2, fill="21415A"); text(s, 0.6, 3.05, 2.6, 1.2, "Later request", size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
for k, (lab, c) in enumerate([("No memory", MUTED), ("Memory only", CORAL), ("Full history", TEAL)]):
    y = 1.75 + k * 1.45
    box(s, 4.2, y, 3.2, 1.1, fill=c); text(s, 4.2, y, 3.2, 1.1, lab, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, 3.22, 3.65, 4.18, y + 0.55); arrow(s, 7.42, y + 0.55, 8.4, 3.65)
box(s, 8.45, 3.05, 4.25, 1.2, fill=TINT, line=LINE); text(s, 8.45, 3.05, 4.25, 1.2, "Two LLM judges + rubric → pass / fail", size=18, bold=True, color=INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 6.0, 12.1, 0.6, [[("Memory: ", {"bold": True}), ("prior extraction pipeline run with Gemma-4-31B and Llama-3.3-70B, several runs each", {})]], size=17, color=TEXT)
footer(s, 5)
s.notes_slide.notes_text_frame.text = ("For each later request we compare three assistants: no memory, memory only, and full history. "
    "Memory comes from the prior extraction pipeline run with two open models. Two LLM judges score each answer against a rubric. "
    "For the audit, 5 annotators judged the memories of 17 real users.")

# ───────────────────────── 6. Results: audit ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Fewer than half of the memories survive review")
cd = CategoryChartData(); cd.categories = ["All memories", "Traits / values", "Preferences", "Concrete facts"]; cd.add_series("kept", (0.43, 0.28, 0.35, 0.82))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(2.1), Inches(6.6), Inches(4.2), cd)
style_chart(gf.chart, [INK, CORAL, CORAL, TEAL], maxv=1.0, size=16); gf.chart.category_axis.reverse_order = True
text(s, 0.6, 1.55, 6.6, 0.5, "Share kept by people, by kind of memory", size=20, bold=True, color=INK)
cd2 = CategoryChartData(); cd2.categories = ["Person vs person", "LLM judge vs person"]; cd2.add_series("alpha", (0.63, 0.31))
gf2 = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.9), Inches(2.1), Inches(4.8), Inches(4.2), cd2)
style_chart(gf2.chart, [TEAL, MUTED], maxv=0.8, pct=False, size=16)
text(s, 7.9, 1.55, 4.8, 0.5, "Keep/drop agreement (α)", size=20, bold=True, color=INK)
footer(s, 6)
s.notes_slide.notes_text_frame.text = ("Left: people kept only 43 percent of extracted memories. Abstract traits and preferences fail most; concrete facts pass. "
    "Right: two people agree at alpha 0.63; LLM judges agree with people only about half as well. So LLM judges cannot replace human review.")

# ───────────────────────── 7. Results: loss ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Memory loses the detail a later request needs")
box(s, 0.6, 2.1, 5.6, 3.6, fill=TINT)
text(s, 0.95, 2.35, 5.0, 3.2, [
    [("User wrote", {"bold": True, "size": 15, "color": MUTED})],
    [("“I can't take 7am Tuesdays, I drop my son at daycare.”", {"size": 20})],
    [("Memory", {"bold": True, "size": 15, "color": MUTED})],
    [("“Has a commitment on Tuesday mornings.”", {"size": 20, "bold": True, "color": CORAL})],
    [("Later request", {"bold": True, "size": 15, "color": MUTED})],
    [("“Make me a gym schedule, I like 7am.”", {"size": 20})]], spacing=6)
cd = CategoryChartData(); cd.categories = ["0", "1", "2", "3", "4", "5"]; cd.add_series("details", (0.694, 0.139, 0.089, 0.039, 0.017, 0.022))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.7), Inches(2.1), Inches(6.0), Inches(3.9), cd)
style_chart(gf.chart, [CORAL, MUTED, MUTED, MUTED, MUTED, TEAL], maxv=0.85, size=15)
ca = gf.chart.category_axis; ca.has_title = True; ca.axis_title.text_frame.text = "memory versions (of 5) that keep the detail"
ca.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14); ca.axis_title.text_frame.paragraphs[0].runs[0].font.bold = False
text(s, 6.7, 1.55, 6.0, 0.5, "180 real details from 80 WildChat users", size=20, bold=True, color=INK)
text(s, 6.7, 6.1, 6.0, 0.4, "Kept = at least half of the detail's names and numbers appear in the memory", size=12, italic=True, color=MUTED)
footer(s, 7)
s.notes_slide.notes_text_frame.text = ("Left: the time and the reason are gone, so a 7am Tuesday workout no longer looks like a conflict. "
    "Right: we mined 180 details real WildChat users wrote and checked five memory versions from two extractors. "
    "Most details are kept by none of them; almost none are kept by all. The loss is systematic, not bad luck.")

# ───────────────────────── 8. Takeaways ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, INK)
title(s, "Takeaways", dark=True)
items = ["Fewer than half of extracted memories hold up under human review",
         "Abstract traits fail; concrete facts survive",
         "People agree on what the user said, and disagree on how far it generalizes",
         "LLM judges agree with people only half as well as people agree with each other",
         "Memory consistently drops the specific details later requests need"]
for i, h in enumerate(items):
    y = 1.65 + i * 1.0
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.6), Inches(y), Inches(0.6), Inches(0.6)); c.fill.solid(); c.fill.fore_color.rgb = rgb(AMBER); c.line.fill.background()
    tf = c.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = str(i + 1); r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = rgb(INK); r.font.name = HEAD
    text(s, 1.5, y, 11.2, 0.6, h, size=24, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 8, dark=True)
s.notes_slide.notes_text_frame.text = ("To sum up: fewer than half of extracted memories hold up under human review; abstract traits fail and concrete facts survive. "
    "People agree on what the user said but disagree on how far it generalizes. LLM judges agree with people only half as well as people agree with each other. "
    "And memory consistently drops the specific details that later requests need. Thank you!")

out = "/home/lechenz3/nlp-proj/docs/CS546_Group24_presentation.pptx"
prs.save(out); print("saved", out)
