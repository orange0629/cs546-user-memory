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
title(s, "Existing benchmarks test clear, unconditional memories",
      "Preferences are written down first, so they arrive clean: stated once, true everywhere")
rows = [("Benchmarks", "How a preference appears"),
        ("LoCoMo · PersonaMem-v2 · CUPID", "written into a persona, then voiced in the chat; any context is spelled out"),
        ("AlpsBench · Mem0 / A-MEM evaluations", "a fact the user stated, scored on whether it is recalled")]
tbl = s.shapes.add_table(len(rows), 2, Inches(0.6), Inches(2.0), Inches(12.1), Inches(2.1)).table
for c, wdt in enumerate([4.2, 7.9]): tbl.columns[c].width = Inches(wdt)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c); cell.text = ""; cell.fill.solid(); cell.fill.fore_color.rgb = rgb(INK if r == 0 else (TINT if r % 2 else WHITE))
        cell.margin_left = Inches(0.15); cell.margin_top = Inches(0.1); cell.margin_bottom = Inches(0.1)
        run = cell.text_frame.paragraphs[0].add_run(); run.text = val
        run.font.name = BODY; run.font.size = Pt(16); run.font.bold = (r == 0 or c == 0); run.font.italic = False
        run.font.color.rgb = rgb(WHITE if r == 0 else TEXT)
box(s, 0.6, 4.5, 12.1, 2.0, fill="FDEEE9")
text(s, 0.9, 4.65, 11.5, 0.4, "Real memory is conditional", size=18, bold=True, color=CORAL)
text(s, 0.9, 5.1, 11.5, 1.3, [
    [("“Shorten this email to my landlord, he hates long messages.”", {"italic": True})],
    [("→ true for emails to the landlord, false for an exam explanation. ", {}),
     ("The hard part is the condition, not the fact, and it is what clean, pre-written preferences leave out.", {"bold": True})]], size=17, spacing=6)
footer(s, 3)
s.notes_slide.notes_text_frame.text = "So how do existing benchmarks test memory? LoCoMo, PersonaMem and CUPID write the preference into a persona first, then generate a chat that voices it. AlpsBench and the evaluations of memory systems like Mem0 check whether a stated fact gets recalled. Either way, the preference arrives clean: 'I'm vegetarian', remember vegetarian. Stated once, true everywhere. But real memory is conditional. 'Shorten this email to my landlord' is true for emails to the landlord, and wrong for an exam explanation. The hard part is the condition, not the fact, and that's exactly what clean, pre-written preferences leave out. So we asked: what happens with the messy, conditional memories real users produce?"

# ───────────────────────── 4. Approach ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Our approach: audit memories, then stress-test them")
box(s, 0.6, 2.0, 2.7, 1.4, fill="21415A"); text(s, 0.8, 2.0, 2.3, 1.4, [[("Real histories", {"bold": True, "size": 18})], "WildChat users"], size=14, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
box(s, 3.75, 2.0, 2.7, 1.4, fill=MUTED); text(s, 3.95, 2.0, 2.3, 1.4, [[("Existing extractor", {"bold": True, "size": 18})], "pipeline from prior work"], size=14, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 3.32, 2.7, 3.73, 2.7); arrow(s, 6.47, 2.5, 7.1, 2.4); arrow(s, 6.47, 2.9, 7.1, 4.9)
box(s, 7.15, 1.5, 5.55, 2.1, fill=TINT); pill(s, 7.4, 1.7, 1.2, "A · Audit", TEAL)
text(s, 7.4, 2.2, 5.1, 0.8, "People keep / edit / drop each memory and tag the error type", size=17)
text(s, 7.4, 3.0, 5.1, 0.5, "17 real users · 402 extracted memories · 5 annotators", size=14, color=MUTED)
box(s, 7.15, 3.85, 5.55, 2.45, fill=TINT); pill(s, 7.4, 4.05, 1.6, "B · Stress test", CORAL)
text(s, 7.4, 4.55, 5.1, 0.8, "Mine details users wrote that memory lost; ask a later request that needs them", size=17)
text(s, 7.4, 5.35, 5.1, 0.8, "79 real users · answered with no memory, memory only, or full history · 2 extractors × 2 answer models", size=14, color=MUTED)
text(s, 0.6, 3.95, 6.1, 0.5, "Why this design", size=20, font=HEAD, bold=True, color=INK)
text(s, 0.6, 4.5, 6.1, 1.8, [
    [("Real users are ambiguous: ", {"bold": True}), ("hints, one-off tasks, other people's facts", {})],
    [("Extraction is query-agnostic: ", {"bold": True}), ("it can't know what a future request needs", {})]], size=16, spacing=12)
footer(s, 4)
s.notes_slide.notes_text_frame.text = "We took real users from WildChat, a public dataset of ChatGPT conversations, and ran an existing memory extractor from prior work on them. Then we asked two questions. First, the audit: are these memories any good? People went through all 402 memories of 17 users and kept, edited or dropped each one. Second, the stress test: does memory keep what a later request needs? For 79 real users we found a detail they wrote, asked a later request that depends on it, and answered it three ways: with no memory, with only the memory, and with the full chat history. We repeated this with two extractors and two answer models, and two LLM judges scored the answers. The key insight: the extractor writes memory before it knows what you'll ask next, so it has to guess what matters. Let's start with the audit."

# ───────────────────────── 6. Results: audit ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Fewer than half of the memories survive human review",
      "5 annotators judged each extracted memory against the user's full history: keep, edit, or drop")
text(s, 0.6, 1.95, 6.4, 0.4, "Which memories do humans keep?", size=18, bold=True, color=INK)
s.shapes.add_picture("fig_keep_by_kind.png", Inches(0.6), Inches(2.4), width=Inches(5.9))
text(s, 0.6, 6.35, 6.4, 0.6, "Each dot is one kind of memory (count in brackets). Abstract traits and preferences are mostly dropped; concrete activities are kept.",
     size=13, color=MUTED)
text(s, 7.4, 1.95, 5.3, 0.4, "Can an LLM judge replace a human?", size=18, bold=True, color=INK)
s.shapes.add_picture("fig_agreement.png", Inches(7.4), Inches(2.4), width=Inches(4.95))
text(s, 7.4, 6.35, 5.3, 0.6, "Agreement between two raters on the same memories (1 = perfect, 0 = chance). Models agree with each other more than with humans.",
     size=13, color=MUTED)
footer(s, 5)
s.notes_slide.notes_text_frame.text = "Here's what we did for the audit. We took 17 real WildChat users, each with several conversations, and ran the extractor from prior work on them. It produced 402 memories, about 24 per user. Then our five annotators read each user's full chat history next to the memories, and labeled every memory keep, edit or drop, with a reason, like 'not supported', 'too general', 'only about one task', or 'about someone else'. Every annotator also did the same two shared users, so we can measure how much people agree. On the left, we grouped the memories by kind. Each dot is one kind, its position is the share that annotators kept, and its size is how many memories there were. Overall only 43 percent survive. Concrete activities, like 'is working on a multi-threaded program', mostly survive; abstract traits, like 'values precision', are mostly dropped. On the right is agreement, measured with Krippendorff's alpha: 1 means perfect agreement, 0 means chance. Our annotators agree at 0.63. Then we gave two LLMs, Gemma and Qwen, the exact same guideline and the same view, and compared their labels with ours. They reach only 0.37 and 0.25. Interestingly, the two models agree with each other more than with us. So LLM judges can't replace human review here."

# ───────────────────────── 6b. Qualitative ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "What the dropped memories look like", "Real memories from the extractor that our annotators dropped, with the reason")
cards = [("The ad's audience, not the user", "Runs “QC Handyman” and asks for help writing ads to property owners",
          "“The user may not have extensive experience with property renovation.”", "the user is the renovation business"),
         ("Someone else's preference", "Asks for Christmas gift ideas for his girlfriend, who loves to travel",
          "“The user values experiences over material gifts.”", "that describes the girlfriend"),
         ("A speculative leap", "Asks once: “What does research suggest about taking GABA supplements?”",
          "“The user may be experiencing stress or anxiety.”", "one question says nothing about their health"),
         ("One question becomes an identity", "Asks how many songs the YouTube audio library has",
          "“The user is likely a content creator on YouTube.”", "one lookup is not a career")]
for k, (tag, did, mem, why) in enumerate(cards):
    x = 0.6 + (k % 2) * 6.15; y = 1.95 + (k // 2) * 2.45
    box(s, x, y, 5.95, 2.25, fill=TINT)
    pill(s, x + 0.25, y + 0.2, 3.3, tag, CORAL)
    text(s, x + 0.25, y + 0.7, 5.45, 1.5, [[("User: ", {"bold": True, "color": MUTED}), (did, {})],
         [("Memory: ", {"bold": True, "color": MUTED}), (mem, {"bold": True, "color": CORAL})],
         [("Why dropped: ", {"bold": True, "color": MUTED}), (why, {"italic": True})]], size=15, spacing=6)
footer(s, 6)
s.notes_slide.notes_text_frame.text = "What do these bad memories actually look like? Here are four real ones our annotators dropped. Top left: a user who runs a handyman business asks for help writing ads to property owners. The memory decides the user has little renovation experience. That was the ad's audience, not the user. Top right: someone asks for gift ideas for his girlfriend, who loves to travel. The memory says the user values experiences over things. That's her, not him. Bottom left: one question about a supplement becomes 'the user may be experiencing anxiety'. Bottom right: one question about YouTube's music library becomes 'the user is a YouTube creator'. In every case the extractor took something true in one context and stored it as a general fact about the person. So far that's about quality. The second question is: even when a memory is fine, does it keep what you will need later?"

# ───────────────────────── 7. Results: loss ─────────────────────────
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
title(s, "Memory loses the detail a later request needs",
      "We mined details real users wrote, then asked a later request that depends on each one")
box(s, 0.6, 1.95, 5.9, 4.0, fill=TINT)
text(s, 0.9, 2.1, 5.4, 3.8, [
    [("Example scenario", {"bold": True, "size": 13, "color": MUTED})],
    [("“My 6-year-old wants a bedtime story. Keep it super simple, nothing scary.”", {"size": 16})],
    [("Memory", {"bold": True, "size": 13, "color": MUTED})],
    [("“Parent of a 6-year-old; values gentle, age-appropriate content.”", {"size": 16, "bold": True, "color": CORAL})],
    [("Later request", {"bold": True, "size": 13, "color": MUTED})],
    [("“Recommend two novels for my vacation.”", {"size": 16})],
    [("With full history: ", {"bold": True, "size": 15, "color": TEAL}), ("adult page-turners, e.g. Project Hail Mary", {"size": 15})],
    [("With memory only: ", {"bold": True, "size": 15, "color": CORAL}), ("“…something heartwarming, to resonate with your role as a parent”", {"size": 15})]], spacing=5)
text(s, 0.6, 6.15, 5.9, 0.6, "The condition (only for the child's story) is lost. Over 79 real users: 63% correct with full history, 26% from memory.", size=15, bold=True, color=INK)
s.shapes.add_picture("fig_memory_vs_history.png", Inches(6.9), Inches(1.85), height=Inches(4.55))
text(s, 6.9, 6.45, 5.8, 0.5, "Each dot is one request: answers right with full history (y) vs memory only (x). Red: always wrong from memory.",
     size=12, color=MUTED)
footer(s, 7)
s.notes_slide.notes_text_frame.text = "Here's what losing a condition looks like. A parent asks for a bedtime story for their six-year-old: keep it simple, nothing scary. The memory stores 'parent of a six-year-old, values gentle, age-appropriate content.' True, but it lost the condition: that preference was for the child's story. Later the parent asks for two novels for their own vacation. With the full history, the assistant recommends normal adult page-turners. From memory, it picks something heartwarming, 'to resonate with your role as a parent'. To measure this at scale, here is what we did. We took 80 other real WildChat users and ran the same extractor on each whole history, the way a deployed assistant would. Then a strong model read the history next to the memory, found something the user wrote that the memory dropped or blurred, and wrote a later request whose right answer depends on it. We checked that each quote really appears in the chat. We answered every request three ways: no memory, memory only, and the full history, and two LLM judges marked each answer right or wrong against a rubric. To make sure this isn't one unlucky run, we tested on memory versions the mining step never saw, from two extractors, with two answer models. In the plot, each dot is one request: up means the full-history assistant got it right, right means the memory assistant did. Two thirds of the dots sit above the diagonal. The red ones are wrong from memory every single time, whichever extractor or answer model we used. Overall, 63 percent correct with the full history, and only 26 percent from memory, barely better than no memory at all."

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
