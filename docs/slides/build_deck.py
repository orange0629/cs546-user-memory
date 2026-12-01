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
s.notes_slide.notes_text_frame.text = "Quick question to start: have you ever told ChatGPT something once, and then it kept bringing it up weeks later, in a context where it made no sense? That's what our project is about. We're Group 24, and we study what AI assistants get wrong when they 'remember' you, and what they lose along the way."

# ───────────────────────── 2. Problem ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Assistants remember you through a few lines of memory",
      "Memory features compress your chats into short notes, before they know what you will ask next")
steps = [("Your chat history", "thousands of words", "21415A"), ("Memory extractor", "an LLM writes notes", MUTED),
         ("Stored memory", "~70 words per user", TEAL), ("Every later answer", "is steered by it", INK)]
for i, (a, b, c) in enumerate(steps):
    x = 0.6 + i * 3.15
    box(s, x, 2.0, 2.7, 1.1, fill=c)
    text(s, x + 0.2, 2.0, 2.3, 1.1, [[(a, {"bold": True, "size": 18})], [(b, {"size": 13, "color": "DCE6EB"})]], color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    if i < 3: arrow(s, x + 2.72, 2.55, x + 3.13, 2.55)
box(s, 0.6, 3.55, 7.5, 2.85, fill=TINT)
text(s, 0.9, 3.75, 7.0, 2.5, [
    [("User, once: ", {"bold": True}), ("“Shorten this email to my landlord, he hates long messages.”", {})],
    [("Memory: ", {"bold": True}), ("“The user prefers short, concise answers.”", {"color": CORAL, "bold": True})],
    [("Weeks later: ", {"bold": True}), ("“Explain backpropagation in depth for my exam.”", {})],
    [("→ a short answer; the memory was too general", {"italic": True, "color": MUTED})]], size=17, spacing=10)
text(s, 8.5, 3.6, 4.25, 0.5, "Why it matters", size=20, font=HEAD, bold=True, color=INK)
text(s, 8.5, 4.2, 4.25, 2.2, [
    [("Errors persist ", {"bold": True}), ("across every future answer", {})],
    [("Evaluation is synthetic: ", {"bold": True}), ("simulated users over-disclose", {})],
    [("No ground truth ", {"bold": True}), ("for real users' memories", {})]], size=16, spacing=12)
footer(s, 2)
s.notes_slide.notes_text_frame.text = "Here's how memory works today. Your chats, often thousands of words, go through an extractor, an LLM that writes a few short notes about you. About seventy words. Those notes are all the assistant carries forward, and they steer every later answer. Look at the example: you ask once to shorten an email, because your landlord hates long messages. The memory writes 'the user prefers short answers'. Weeks later you ask for an in-depth explanation for your exam, and you get a short one. One bad note, and it quietly shapes everything after. So how do we test memory today?"

# ───────────────────────── 3. Prior work ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Earlier benchmarks plant the answer", "The persona is written first, so what to remember is explicit and complete")
rows = [("Benchmark", "Data", "Limitation"),
        ("LoCoMo · PersonaMem-v2", "LLM-generated chats from personas", "synthetic users"),
        ("CUPID", "predefined personas and contexts", "preference known in advance"),
        ("AlpsBench", "real WildChat, filtered by an extractor", "misses what the extractor misses"),
        ("Mem0 · A-MEM", "memory pipelines", "scored on synthetic data")]
tbl = s.shapes.add_table(len(rows), 3, Inches(0.6), Inches(2.1), Inches(12.1), Inches(3.0)).table
for c, wdt in enumerate([3.4, 5.0, 3.7]): tbl.columns[c].width = Inches(wdt)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c); cell.text = ""; cell.fill.solid(); cell.fill.fore_color.rgb = rgb(INK if r == 0 else (TINT if r % 2 else WHITE))
        cell.margin_left = Inches(0.15); cell.margin_top = Inches(0.08); cell.margin_bottom = Inches(0.08)
        run = cell.text_frame.paragraphs[0].add_run(); run.text = val
        run.font.name = BODY; run.font.size = Pt(17); run.font.bold = (r == 0 or c == 0)
        run.font.color.rgb = rgb(WHITE if r == 0 else (CORAL if c == 2 else TEXT))
box(s, 0.6, 5.55, 12.1, 0.9, fill="FDEEE9")
text(s, 0.9, 5.55, 11.6, 0.9, [[("Our angle: ", {"bold": True, "color": CORAL}), ("real users, human-checked memories, and a test of what extraction loses", {})]], size=18, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 3)
s.notes_slide.notes_text_frame.text = "Mostly with synthetic users. LoCoMo, PersonaMem and CUPID write a persona first, then generate the chat from it. So the answer is planted, and it's explicit and complete. Real people aren't like that: they hint, they ask for one-off tasks, they talk about other people. AlpsBench does use real chats, but it keeps only what an extractor already found, so it can't see what the extractor misses. So we asked: what happens with real users, and real memories?"

# ───────────────────────── 4. Approach ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Our approach: audit memories, then stress-test them")
box(s, 0.6, 2.0, 2.7, 1.4, fill="21415A"); text(s, 0.8, 2.0, 2.3, 1.4, [[("Real histories", {"bold": True, "size": 18})], "WildChat users"], size=14, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
box(s, 3.75, 2.0, 2.7, 1.4, fill=MUTED); text(s, 3.95, 2.0, 2.3, 1.4, [[("Existing extractor", {"bold": True, "size": 18})], "pipeline from prior work"], size=14, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 3.32, 2.7, 3.73, 2.7); arrow(s, 6.47, 2.5, 7.1, 2.25); arrow(s, 6.47, 2.9, 7.1, 4.5)
box(s, 7.15, 1.55, 5.55, 1.75, fill=TINT); pill(s, 7.4, 1.75, 1.2, "A · Audit", TEAL)
text(s, 7.4, 2.25, 5.1, 1.0, "People keep / edit / drop each memory and tag the error type", size=17)
box(s, 7.15, 3.75, 5.55, 1.75, fill=TINT); pill(s, 7.4, 3.95, 1.6, "B · Stress test", CORAL)
text(s, 7.4, 4.45, 5.1, 1.0, "Mine details users wrote that memory lost; ask a later request that needs them", size=17)
text(s, 0.6, 3.95, 6.1, 0.5, "Why this design", size=20, font=HEAD, bold=True, color=INK)
text(s, 0.6, 4.5, 6.1, 1.8, [
    [("Real users are ambiguous: ", {"bold": True}), ("hints, one-off tasks, other people's facts", {})],
    [("Extraction is query-agnostic: ", {"bold": True}), ("it can't know what a future request needs", {})]], size=16, spacing=12)
footer(s, 4)
s.notes_slide.notes_text_frame.text = "We took real users from WildChat, a public dataset of ChatGPT conversations, and ran an existing memory extractor from prior work on them. Then we asked two questions. First, the audit: are these memories any good? People went through every memory and kept, edited or dropped it. Second, the stress test: does memory keep what a later request needs? The key insight is that the extractor writes memory before it knows what you'll ask next, so it has to guess what matters."

# ───────────────────────── 5. Setup ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Experimental setup")
box(s, 0.6, 2.05, 2.4, 1.0, fill="21415A"); text(s, 0.6, 2.05, 2.4, 1.0, "Later request", size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
for k, (lab, c) in enumerate([("No memory", MUTED), ("Memory only", CORAL), ("Full history", TEAL)]):
    y = 1.4 + k * 1.15
    box(s, 3.8, y, 2.8, 0.85, fill=c); text(s, 3.8, y, 2.8, 0.85, lab, size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    arrow(s, 3.02, 2.55, 3.78, y + 0.42); arrow(s, 6.62, y + 0.42, 7.4, 2.55)
box(s, 7.45, 2.05, 5.25, 1.0, fill=TINT, line=LINE); text(s, 7.45, 2.05, 5.25, 1.0, "2 LLM judges + rubric → pass / fail", size=17, bold=True, color=INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
rows = [("Audit data", "17 WildChat users · 402 extracted memories · 5 annotators"),
        ("Stress-test data", "80 WildChat users · lost details mined from their real chats"),
        ("Extractor", "prior attribute pipeline with Gemma-4-31B and Llama-3.3-70B"),
        ("Metrics", "Krippendorff α (agreement) · answer pass rate per condition")]
for k, (h, d) in enumerate(rows):
    y = 4.65 + k * 0.52
    text(s, 0.6, y, 2.6, 0.45, h, size=16, bold=True, color=INK)
    text(s, 3.2, y, 9.5, 0.45, d, size=16, color=TEXT)
footer(s, 5)
s.notes_slide.notes_text_frame.text = 'To test that, we compare three versions of the same assistant on the same later request: one with no memory, one with only the extracted memory, and one that sees the full chat history. Two LLM judges score every answer against a rubric. We ran this on real WildChat users, with two different extractor models and two answer models, so no result hinges on one model.'

# ───────────────────────── 6. Results: audit ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Fewer than half of the memories survive human review",
      "Annotators judged each extracted memory: keep, edit, or drop")
text(s, 0.6, 1.95, 6.4, 0.4, "Which memories do people keep?", size=18, bold=True, color=INK)
s.shapes.add_picture("fig_keep_by_kind.png", Inches(0.6), Inches(2.4), width=Inches(5.9))
text(s, 0.6, 6.35, 6.4, 0.6, "Each dot is one kind of memory (count in brackets). Abstract traits and preferences are mostly dropped; concrete activities are kept.",
     size=13, color=MUTED)
text(s, 7.4, 1.95, 5.3, 0.4, "Can an LLM judge replace a person?", size=18, bold=True, color=INK)
s.shapes.add_picture("fig_agreement.png", Inches(7.4), Inches(2.4), width=Inches(4.95))
text(s, 7.4, 6.35, 5.3, 0.6, "Agreement between two raters on the same memories (1 = perfect, 0 = chance). Models agree with each other more than with people.",
     size=13, color=MUTED)
footer(s, 6)
s.notes_slide.notes_text_frame.text = "First result: fewer than half of the extracted memories survive human review. On the left, each dot is a kind of memory. Concrete things, like 'is working on a multi-threaded program', mostly survive. Abstract claims about who you are, like 'values precision', are mostly dropped. On the right: could we just let an LLM judge the memories instead? People agree with each other at 0.63. The LLM judges agree with people only about half as well, but they agree with each other. So models share an idea of a good memory that people don't. That's the quality side. Now, what does memory lose?"

# ───────────────────────── 7. Results: loss ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Memory loses the detail a later request needs",
      "We mined details real users wrote, then asked a later request that depends on each one")
box(s, 0.6, 2.0, 5.6, 3.7, fill=TINT)
text(s, 0.9, 2.2, 5.0, 3.4, [
    [("A real WildChat user wrote", {"bold": True, "size": 14, "color": MUTED})],
    [("“…add a red 4 inch square with a light blue 2 point stroke to center of artboard”", {"size": 18})],
    [("Memory", {"bold": True, "size": 14, "color": MUTED})],
    [("“Uses Adobe Illustrator and automates tasks with JavaScript.”", {"size": 18, "bold": True, "color": CORAL})],
    [("Later request", {"bold": True, "size": 14, "color": MUTED})],
    [("“Generate the code for my standard square graphic.”", {"size": 18})]], spacing=6)
text(s, 0.6, 5.95, 5.6, 0.8, "Over all 79 requests: 63% correct with the full history, 26% from memory, 18% with no memory.", size=15, bold=True, color=INK)
s.shapes.add_picture("fig_memory_vs_history.png", Inches(6.9), Inches(1.85), height=Inches(4.55))
text(s, 6.9, 6.45, 5.8, 0.5, "Each dot is one request: share of answers right with full history (y) vs memory only (x). Red: wrong from memory with every extractor and answer model.",
     size=12, color=MUTED)
footer(s, 7)
s.notes_slide.notes_text_frame.text = "Here's a real WildChat user. They asked for a script to draw a red four-inch square with a light blue two-point stroke. The memory? 'Uses Illustrator and automates tasks with JavaScript.' True, but useless when they later ask for 'my standard square'. We built 79 requests like this, one per real user. In the plot, each dot is one request. Up means the full-history assistant gets it right, right means memory does. Two thirds of the dots sit above the diagonal: the memory lost exactly the detail that mattered. The red ones are wrong from memory every single time, whichever extractor or answer model we used. Overall, 63 percent correct with the full history, and only 26 percent from memory, barely better than no memory at all."

# ───────────────────────── 8. Takeaways ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, INK)
title(s, "Takeaways", dark=True)
items = [("Fewer than half of extracted memories hold up under human review", "abstract traits fail; concrete facts survive"),
         ("The hard part is scope, not facts", "people agree on what the user said, not on how far it generalizes"),
         ("LLM judges cannot replace people", "they agree with people half as well as people agree with each other"),
         ("Memory drops what later requests need", "63% correct with the full history vs 26% from memory")]
for i, (h, d) in enumerate(items):
    y = 1.6 + i * 1.25
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.6), Inches(y), Inches(0.65), Inches(0.65)); c.fill.solid(); c.fill.fore_color.rgb = rgb(AMBER); c.line.fill.background()
    tf = c.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = str(i + 1); r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = rgb(INK); r.font.name = HEAD
    text(s, 1.55, y - 0.08, 11.1, 0.5, h, size=22, font=HEAD, bold=True, color=WHITE)
    text(s, 1.55, y + 0.42, 11.1, 0.4, d, size=16, color="C9D6DE")
footer(s, 8, dark=True)
s.notes_slide.notes_text_frame.text = "So, four things to take away. Most extracted memories don't hold up when people look at them. The hard part isn't the facts, it's scope: how far one conversation generalizes. LLM judges can't stand in for people here. And memory forgets exactly what you'll need later, because it's written before the question exists. So next time your assistant 'remembers' something about you, it might be the wrong thing, or the right thing with the important part missing. Thank you!"

out = "/home/lechenz3/nlp-proj/docs/CS546_Group24_presentation.pptx"
prs.save(out); print("saved", out)
