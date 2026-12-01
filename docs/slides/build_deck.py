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
# motif: a chat bubble shrinking into a memory chip
b1 = box(s, 0.8, 5.05, 2.6, 0.9, fill="21415A", radius=0.3); b2 = box(s, 3.75, 5.2, 1.4, 0.6, fill="2E5A73", radius=0.3); b3 = box(s, 5.5, 5.3, 0.6, 0.4, fill=TEAL, radius=0.3)
text(s, 0.95, 5.2, 2.3, 0.6, "full history", size=14, color="C9D6DE", anchor=MSO_ANCHOR.MIDDLE)
text(s, 3.85, 5.25, 1.2, 0.5, "memory", size=12, color="C9D6DE", anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.8, 6.35, 11.5, 0.4, "Agam Goyal · Lechen Zhang · Michelle Huang · Yijun Liu · Yuchen Wu", size=16, color=WHITE)
s.notes_slide.notes_text_frame.text = ("Hi, we are Group 24. Our project asks a simple question: when an AI assistant 'remembers' you, "
    "what does that memory actually get right, and what does it lose?")

# ───────────────────────── 2. Problem ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Assistants remember you through a few lines of memory",
      "ChatGPT-style memory compresses your chats into short notes, before it knows what you will ask next")
# flow
steps = [("Your chat history", "thousands of words", "21415A"), ("Memory extractor", "an LLM writes notes", MUTED),
         ("Stored memory", "~70 words per user", TEAL), ("Every later answer", "is steered by it", INK)]
for i, (a, b, c) in enumerate(steps):
    x = 0.6 + i * 3.15
    bx = box(s, x, 2.15, 2.7, 1.15, fill=c)
    text(s, x + 0.2, 2.25, 2.3, 0.5, a, size=17, bold=True, color=WHITE)
    text(s, x + 0.2, 2.75, 2.3, 0.4, b, size=13, color="DCE6EB")
    if i < 3: arrow(s, x + 2.72, 2.72, x + 3.13, 2.72)
# example
box(s, 0.6, 3.75, 7.5, 2.95, fill=TINT)
text(s, 0.9, 3.9, 7.0, 0.4, "THE FAILURE WE STUDY (example from our proposal)", size=12, bold=True, color=MUTED)
text(s, 0.9, 4.35, 7.0, 2.3, [
    [("User, once: ", {"bold": True}), ("“Shorten this email to my landlord, he hates long messages.”", {})],
    [("Memory: ", {"bold": True}), ("“The user prefers short, concise answers.”", {"color": CORAL, "bold": True})],
    [("Weeks later: ", {"bold": True}), ("“Explain backpropagation in depth, I have an exam Friday.”", {})],
    [("→ The assistant gives a short answer. The memory was too general.", {"italic": True, "color": MUTED})]], size=16, spacing=8)
text(s, 8.5, 3.85, 4.25, 0.4, "Why it matters", size=20, font=HEAD, bold=True, color=INK)
text(s, 8.5, 4.4, 4.25, 2.4, [
    [("Errors persist. ", {"bold": True}), ("One bad memory shapes every future answer.", {})],
    [("Evaluation is synthetic. ", {"bold": True}), ("Simulated users over-disclose, so inferring them is too easy.", {})],
    [("No ground truth ", {"bold": True}), ("for what a good memory of a real user is.", {})]], size=15, spacing=10)
footer(s, 2)
s.notes_slide.notes_text_frame.text = ("Memory features compress your chats into a few notes. The extractor writes them before it knows your next request. "
    "If a note is too general, like turning 'shorten this email' into 'prefers short answers', it silently steers every later answer. "
    "And today we mostly test this on synthetic users, who state their preferences far more explicitly than real people.")

# ───────────────────────── 3. Prior work ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Earlier benchmarks write the persona first, then the chat",
      "So the information to remember is planted, explicit and complete")
rows = [("Benchmark / system", "How the data is made", "Limitation"),
        ("LoCoMo (Maharana et al., 2024)", "persona + event graph → LLM-generated dialogue", "synthetic users"),
        ("PersonaMem-v2 (Jiang et al., 2025)", "simulated users with implicit preferences", "synthetic users"),
        ("CUPID (Kim et al., 2025)", "predefined personas and contexts", "intended preference known in advance"),
        ("AlpsBench (Xiao et al., 2026)", "real WildChat, filtered by model-extracted memories", "misses what the extractor misses"),
        ("Mem0, A-MEM (2025)", "memory pipelines, scored on synthetic benchmarks", "no human reference memories")]
tbl = s.shapes.add_table(len(rows), 3, Inches(0.6), Inches(2.05), Inches(12.1), Inches(3.4)).table
for c, wdt in enumerate([3.6, 5.2, 3.3]): tbl.columns[c].width = Inches(wdt)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c); cell.text = ""; cell.fill.solid(); cell.fill.fore_color.rgb = rgb(INK if r == 0 else (TINT if r % 2 else WHITE))
        cell.margin_left = Inches(0.12); cell.margin_top = Inches(0.06); cell.margin_bottom = Inches(0.06)
        p = cell.text_frame.paragraphs[0]; run = p.add_run(); run.text = val
        run.font.name = BODY; run.font.size = Pt(15); run.font.bold = (r == 0 or c == 0)
        run.font.color.rgb = rgb(WHITE if r == 0 else (CORAL if c == 2 else TEXT))
box(s, 0.6, 5.75, 12.1, 0.95, fill="FDEEE9")
text(s, 0.9, 5.85, 11.6, 0.75, [[("Gap: ", {"bold": True, "color": CORAL}),
     ("no human-refined reference memories from real conversations, and no test of what extraction loses before it knows the question.", {})]],
     size=17, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 3)
s.notes_slide.notes_text_frame.text = ("Prior benchmarks like LoCoMo, PersonaMem and CUPID generate the conversation from a persona they wrote first. "
    "The answer is planted. AlpsBench uses real chats but filters them with the extractor itself, so it cannot see what the extractor misses. "
    "Nobody has human reference memories for real users, or tests what gets lost.")

# ───────────────────────── 4. Approach ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Our approach: audit real memories, stress-test losses",
      "Start from real WildChat users and the memories an existing extractor actually wrote")
box(s, 0.6, 2.2, 2.7, 1.5, fill="21415A"); text(s, 0.8, 2.35, 2.3, 1.2, [[("Real histories", {"bold": True, "size": 18})], "WildChat users, several conversations each"], size=14, color=WHITE)
box(s, 3.75, 2.2, 2.7, 1.5, fill=MUTED); text(s, 3.95, 2.35, 2.3, 1.2, [[("Existing extractor", {"bold": True, "size": 18})], "attribute pipeline from prior work (Zhang et al., 2026)"], size=14, color=WHITE)
arrow(s, 3.32, 2.95, 3.73, 2.95); arrow(s, 6.47, 2.75, 7.1, 2.4); arrow(s, 6.47, 3.15, 7.1, 4.75)
box(s, 7.15, 1.85, 5.55, 2.05, fill=TINT)
pill(s, 7.4, 2.0, 1.15, "A · Audit", TEAL)
text(s, 7.4, 2.45, 5.1, 1.4, [[("Human refinement. ", {"bold": True}), ("5 annotators keep / edit / drop each memory, mark stated vs inferred, tag the error.", {})],
     [("→ reference memories + what makes a memory good", {"color": TEAL, "bold": True})]], size=15, spacing=6)
box(s, 7.15, 4.15, 5.55, 2.25, fill=TINT)
pill(s, 7.4, 4.3, 1.55, "B · Stress test", CORAL)
text(s, 7.4, 4.75, 5.1, 1.6, [[("Find details the user really wrote that memory lost, ", {"bold": True}),
     ("then write a later request that depends on them. Answer it with the full history vs with the memory only.", {})],
     [("→ cases that are easy with the history, hard from memory", {"color": CORAL, "bold": True})]], size=15, spacing=6)
text(s, 0.6, 4.15, 6.1, 0.4, "Why this design", size=20, font=HEAD, bold=True, color=INK)
text(s, 0.6, 4.65, 6.1, 2.0, [
    [("Real users are ambiguous: ", {"bold": True}), ("indirect hints, one-off tasks, other people's facts.", {})],
    [("Extraction is query-agnostic: ", {"bold": True}), ("it compresses before the question exists, so it can't know what to keep.", {})],
    [("Measure, don't assume: ", {"bold": True}), ("every claim checked across runs, models and judges.", {})]], size=15, spacing=8)
footer(s, 4)
s.notes_slide.notes_text_frame.text = ("We start from real WildChat users and run an existing extraction pipeline on them. Then two things. "
    "A: people audit every memory, keep, edit or drop, and say why. B: a stress test. We find details the user really wrote that the memory lost, "
    "write a later request that needs that detail, and compare an assistant that sees the full history with one that only sees the memory.")

# ───────────────────────── 5. Setup ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Experimental framework", "Open models served with vLLM on 4× L40S; all code and data on GitHub")
cards = [("Data", TEAL, ["17 WildChat users, 402 extracted memories (pilot)", "5 annotators; 2 shared histories for agreement",
          "249 judgments finished so far (2 annotators)", "80 WildChat users for the stress test"]),
         ("Systems & baselines", INK, ["Extractor: prior attribute pipeline, per-conversation + merge and whole-history",
          "Run with Gemma-4-31B and Llama-3.3-70B", "LLM-as-judge baseline: Gemma-4-31B, Qwen3.5-27B", "Answer models: the same two"]),
         ("Metrics", AMBER, ["Keep rate of memories", "Krippendorff α: human–human vs model–human", "Leave-one-user-out AUC for cheap filters",
          "Pass rate of later answers: no memory / full history / memory"]),
         ("Rigor", CORAL, ["3–5 extraction runs per setting", "A pass needs two judges to agree (96–97% agreement)",
          "Lost details mined on one run, tested on 5 held-out memory sets", "Every finding checked on a second model family"])]
for i, (h, c, items) in enumerate(cards):
    x = 0.6 + (i % 2) * 6.15; y = 2.0 + (i // 2) * 2.45
    box(s, x, y, 5.95, 2.25, fill=TINT)
    pill(s, x + 0.25, y + 0.2, 2.2, h, c)
    text(s, x + 0.25, y + 0.7, 5.45, 1.5, ["• " + t for t in items], size=14, spacing=3)
footer(s, 5)
s.notes_slide.notes_text_frame.text = ("Data: 17 real users and 402 memories for the audit, 80 users for the stress test. "
    "The extractor is the attribute pipeline from prior work, run with two open models. Baselines are LLM judges. "
    "We report keep rates, Krippendorff's alpha, and pass rates of later answers in three conditions. Every result is checked across runs and model families.")

# ───────────────────────── 6. Results: audit ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Fewer than half of the memories survive review")
box(s, 0.6, 1.55, 3.3, 5.15, fill=INK)
text(s, 0.85, 1.85, 2.9, 1.2, "43%", size=66, font=HEAD, bold=True, color=AMBER)
text(s, 0.85, 3.1, 2.9, 0.8, "of extracted memories kept by annotators (keep or edit). LLM judges can't replace them →", size=16, color=WHITE)
text(s, 0.85, 4.15, 2.9, 2.4, [[("Where people disagree: ", {"bold": True, "color": AMBER})],
     "does one task reveal a lasting trait? “helped write an R&B song” → “enjoys R&B”"], size=14, color="DCE6EB", spacing=6)
# chart 1: keep rate by type
cd = CategoryChartData(); cd.categories = ["Values / traits", "Preferences", "Identity", "About others", "Concrete activity"]
cd.add_series("kept", (0.28, 0.35, 0.52, 0.58, 0.82))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(4.15), Inches(1.95), Inches(4.5), Inches(4.0), cd)
style_chart(gf.chart, [CORAL, CORAL, MUTED, MUTED, TEAL], maxv=1.0, size=13)
gf.chart.category_axis.reverse_order = True
text(s, 4.15, 1.55, 4.5, 0.4, "Kept, by kind of memory", size=16, bold=True, color=INK)
text(s, 4.15, 6.0, 4.5, 0.6, "Abstract claims about the person fail; concrete facts pass", size=13, italic=True, color=MUTED)
# chart 2: agreement
cd2 = CategoryChartData(); cd2.categories = ["Human vs human", "Gemma-4-31B vs human", "Qwen3.5-27B vs human"]
cd2.add_series("alpha", (0.63, 0.37, 0.25))
gf2 = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(8.95), Inches(1.95), Inches(3.8), Inches(4.0), cd2)
style_chart(gf2.chart, [TEAL, MUTED, MUTED], maxv=0.8, pct=False, size=12)
text(s, 8.95, 1.55, 3.8, 0.4, "Keep/drop agreement (α)", size=16, bold=True, color=INK)
text(s, 8.95, 6.0, 3.8, 0.6, "Same 49 shared memories; the two models agree with each other more than with people", size=13, italic=True, color=MUTED)
footer(s, 6)
s.notes_slide.notes_text_frame.text = ("Result one, the audit. Only 43 percent of extracted memories survive. Abstract trait claims fail most, concrete facts pass. "
    "People agree moderately, alpha 0.63, and they disagree on one question: does one task reveal a lasting trait? "
    "LLM judges given the same guideline agree with people far less, 0.25 to 0.37. So we can't automate the audit yet.")

# ───────────────────────── 7. Results: loss ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Memory loses exactly the detail a later request needs")
# example card (real WildChat)
box(s, 0.6, 1.55, 6.6, 2.45, fill=TINT)
pill(s, 0.85, 1.72, 2.6, "Real WildChat user", INK)
text(s, 0.85, 2.2, 6.1, 1.8, [
    [("User wrote: ", {"bold": True}), ("“What if I want to read two different GPIO?”", {})],
    [("Memory kept: ", {"bold": True}), ("“The user is working with an STM32F0 microcontroller.”", {"color": CORAL, "bold": True})],
    [("Later request: ", {"bold": True}), ("“How do I configure the ADC for my STM32 project?”  needs 2 channels", {})]], size=15, spacing=7)
box(s, 0.6, 4.2, 6.6, 2.5, fill=TINT)
pill(s, 0.85, 4.37, 2.6, "Constructed scenario", MUTED)
text(s, 0.85, 4.85, 6.1, 1.8, [
    [("User wrote: ", {"bold": True}), ("“I can't take the 7am Tuesday shifts, I drop my son at daycare.”", {})],
    [("Memory kept: ", {"bold": True}), ("“The user has a regular commitment on Tuesday mornings.”", {"color": CORAL, "bold": True})],
    [("Later request: ", {"bold": True}), ("“Make me a weekly gym schedule, I like 7am.”  time and reason are gone", {})]], size=15, spacing=7)
stats = [("57%", "of real details the user wrote are lost in all 5 held-out memory sets (only 2% kept by all)", CORAL),
         ("~70", "words of memory per user, from histories of thousands of words", INK),
         ("49%", "of personalization in later answers comes from memories people had rejected", AMBER)]
for i, (n, lab, c) in enumerate(stats):
    y = 1.55 + i * 1.75
    text(s, 7.6, y, 1.9, 1.0, n, size=48, font=HEAD, bold=True, color=c, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 9.55, y + 0.05, 3.2, 1.3, lab, size=15, color=TEXT, anchor=MSO_ANCHOR.MIDDLE)
text(s, 7.6, 6.35, 5.1, 0.4, "80 users, 274 mined requests; lexical check of each detail in Gemma-4-31B and Llama-3.3-70B memories (3 runs each)", size=11, italic=True, color=MUTED)
footer(s, 7)
s.notes_slide.notes_text_frame.text = ("Result two, the stress test. Here is a real user: they asked about reading two GPIO pins. The memory just says 'works with an STM32'. "
    "A later ADC question needs exactly the two channels. Whole-history memory is about 70 words per user, and 57 percent of the details we mined "
    "are lost in every held-out memory set, so this is systematic, not one unlucky run. And when memories are used, half of the personalization "
    "comes from memories people had already rejected.")

# ───────────────────────── 8. Conclusions ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, INK)
title(s, "What we learned", dark=True)
items = [("1", "The hard part is scope, not facts", "People agree on what the user said and disagree on how far it generalizes. Extractors over-generalize."),
         ("2", "We can't automate the judgment yet", "Extractor confidence and LLM judges do not reproduce human verdicts. Human refinement is needed."),
         ("3", "Memory forgets what the future needs", "Query-agnostic compression drops specific details; real ‘lost detail’ requests make a hard, realistic test.")]
for i, (n, h, d) in enumerate(items):
    y = 1.55 + i * 1.45
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.6), Inches(y), Inches(0.7), Inches(0.7)); c.fill.solid(); c.fill.fore_color.rgb = rgb(AMBER); c.line.fill.background()
    tf = c.text_frame; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = n; r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = rgb(INK); r.font.name = HEAD
    text(s, 1.6, y - 0.05, 11.0, 0.5, h, size=22, font=HEAD, bold=True, color=WHITE)
    text(s, 1.6, y + 0.48, 11.0, 0.7, d, size=16, color="C9D6DE")
box(s, 0.6, 5.95, 12.1, 0.85, fill="21415A")
text(s, 0.9, 6.0, 11.6, 0.75, [[("Next: ", {"bold": True, "color": AMBER}),
     ("finish all 5 annotators · human-validate the mined requests · add Mem0 / A-MEM · compare original vs refined memories downstream", {})]],
     size=16, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 8, dark=True)
s.notes_slide.notes_text_frame.text = ("Three takeaways. One: the hard part is scope, not facts. Two: neither the extractor's confidence nor LLM judges can replace "
    "human judgment yet. Three: memory compresses before it knows the question, so it drops the specific details a later request needs, "
    "and mining those from real chats gives a realistic, hard benchmark. Next we finish annotation, validate the mined requests with people, "
    "and add Mem0 and A-MEM. Thanks!")

out = "/home/lechenz3/nlp-proj/docs/CS546_Group24_presentation.pptx"
prs.save(out); print("saved", out)
