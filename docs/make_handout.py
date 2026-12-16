"""Build docs/team24_handout.pdf: the one-page project handbook (A4).

Every number on it comes from the README's main results and the notebooks in analysis/.
Run from anywhere with the project's Python environment:  python docs/make_handout.py
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.graphics.shapes import Drawing, Polygon, String

OUT = Path(__file__).with_name("team24_handout.pdf")

# Arial if the system has it (macOS, Windows), otherwise ReportLab's built-in Helvetica
FONT, BOLD = "Helvetica", "Helvetica-Bold"
for folder in [Path("/System/Library/Fonts/Supplemental"), Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/msttcorefonts")]:
    regular, bold = folder / "Arial.ttf", folder / "Arial Bold.ttf"
    if not bold.exists():
        bold = folder / "arialbd.ttf"
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("Arial", str(regular)))
        pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold)))
        pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial", boldItalic="Arial-Bold")
        FONT, BOLD = "Arial", "Arial-Bold"
        break

RUST = colors.HexColor("#A64B1C")
BLUE = colors.HexColor("#2D5F7F")
DARK = colors.HexColor("#2B1D17")
CREAM = colors.HexColor("#F6F0E9")
INK = colors.HexColor("#1A1A1A")
GREY = colors.HexColor("#555555")

SIZE = 7.1
title = ParagraphStyle("title", fontName=BOLD, fontSize=17, leading=21, textColor=INK)
sub = ParagraphStyle("sub", fontName=FONT, fontSize=8, leading=10, textColor=INK)
h2 = ParagraphStyle("h2", fontName=BOLD, fontSize=10, leading=12, textColor=RUST, spaceBefore=5, spaceAfter=2.5)
cell = ParagraphStyle("cell", fontName=FONT, fontSize=SIZE, leading=SIZE + 1.6, textColor=INK)
cell_b = ParagraphStyle("cell_b", parent=cell, fontName=BOLD)
head = ParagraphStyle("head", parent=cell, fontName=BOLD, textColor=colors.white)
note = ParagraphStyle("note", parent=cell, fontSize=7.4, leading=9.2)
box_t = ParagraphStyle("box_t", fontName=BOLD, fontSize=9.4, leading=12, alignment=TA_CENTER, textColor=INK)
box_s = ParagraphStyle("box_s", fontName=FONT, fontSize=7, leading=8.6, alignment=TA_CENTER, textColor=GREY)
foot = ParagraphStyle("foot", parent=cell, fontSize=7, leading=8.8, textColor=GREY)


def P(text, style=cell):
    return Paragraph(text, style)


def table(rows, widths, first_col_bold=True):
    data = [[P(h, head) for h in rows[0]]]
    for r in rows[1:]:
        data.append([P(r[0], cell_b if first_col_bold else cell)] + [P(c) for c in r[1:]])
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), DARK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.1),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
        ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor("#D9CFC4")),
    ]
    style += [("BACKGROUND", (0, i), (-1, i), CREAM) for i in range(2, len(data), 2)]
    t.setStyle(TableStyle(style))
    return t


def chain_box(name, detail, colour, width):
    t = Table([[P(name, box_t)], [P(detail, box_s)]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1, colour),
        ("LINEABOVE", (0, 0), (-1, 0), 3.5, colour),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 5),
    ]))
    return t


def arrow(label, width):
    d = Drawing(width, 34)
    d.add(String(width / 2, 25, label, fontName=BOLD, fontSize=7, fillColor=RUST, textAnchor="middle"))
    y = 13
    d.add(Polygon([6, y - 3, width - 14, y - 3, width - 14, y - 7, width - 4, y, width - 14, y + 7, width - 14, y + 3, 6, y + 3],
                  fillColor=RUST, strokeColor=None))
    return d


def build():
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=34, rightMargin=34, topMargin=26, bottomMargin=20,
                            title="Weather, Cocoa & Chocolate Prices: project handbook", author="Team 24")
    W = A4[0] - 68
    s = []
    s.append(P("Weather, Cocoa &amp; Chocolate Prices — project handbook", title))
    s.append(P("Team 24 · Project Labs Basecamp · December 2026 · <b>Question:</b> how do weather and climate in Côte d’Ivoire "
               "and Ghana (~60% of world cocoa) affect the cocoa price, and how much of that reaches chocolate prices?", sub))
    s.append(Spacer(1, 7))

    bw, aw = (W - 3 * 36) / 4, 36
    chain = Table([[chain_box("Weather &amp; climate", "ERA5 rain and temperature<br/>ONI/RONI · GISTEMP", BLUE, bw), arrow("Link 1", aw),
                    chain_box("Harvest", "FAOSTAT production<br/>per country, by season", RUST, bw), arrow("Link 2", aw),
                    chain_box("Cocoa price", "World Bank, inflation-adjusted<br/>CFTC funds · dollar–euro rate", RUST, bw), arrow("Link 3", aw),
                    chain_box("Chocolate prices", "US PPI chocolate (makers)<br/>US CPI candy (shops)", RUST, bw)]],
                  colWidths=[bw, aw, bw, aw, bw, aw, bw])
    chain.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    s.append(chain)

    s.append(P("The three links: question, method, result", h2))
    s.append(table([
        ["Link", "Question", "Data and method", "Result"],
        ["1 · Weather → harvest", "Does unusual weather in the growing season change the harvest?",
         "Season change in production and yield (FAOSTAT, 65 country-seasons) on Apr–Mar rain, temperature, heat days ≥ 35 °C "
         "and ONI. OLS with HC1 errors; reduced form. Seasons with extreme heat, a dry season or El Niño against a typical season.",
         "<b>Extremes matter, averages don’t:</b> +10 days ≥ 35 °C → yield −3.7% (p = 0.008), combined harvest −3.3% "
         "(p = 0.023, <b>causal</b>). Against a typical season: extreme heat −7%, dry season −10%, El Niño +1%. "
         "El Niño alone: no clear effect."],
        ["2 · Harvest &amp; weather → cocoa price", "Do smaller harvests, or the weather itself, move the world price? Can weather forecast it?",
         "(a) Season price change on combined harvest change (30 seasons), OLS and IV/2SLS; with the dollar–euro rate. "
         "(b) Monthly price on 12 months of weather lags + Granger. (c) Gradient boosting, walk-forward. "
         "(d) Season forecast, walk-forward. (e) Local projections.",
         "<b>10% smaller harvest → +13% real price</b> (p = 0.004; +15.6% with the dollar); IV +15.5%, but weak instruments "
         "(F ≈ 7): likely, not proven causal. <b>Weather can’t forecast it:</b> forecast error next month 5.2 vs 5.0 for the "
         "baseline (p = 0.41), next season 19.0 vs 16.3 (p = 0.18)."],
        ["3 · Cocoa → chocolate prices", "How much of a cocoa price rise reaches chocolate, and how fast?",
         "Monthly change in US PPI chocolate and CPI candy on 0–24 months of cocoa price changes (distributed lag, Newey–West errors).",
         "<b>10% cocoa rise → +0.9% makers’, +0.7% candy prices</b> after 24 months; nothing for ~9 months. Association (US only)."],
    ], [W * 0.115, W * 0.165, W * 0.34, W * 0.38]))
    s.append(Spacer(1, 4))
    s.append(P("<b>Case study 2023/24:</b> wet 2023 rains → strong El Niño (ONI 2.0) → dry, hot Dec–Feb → harvest −25% → real price "
               "nearly tripled. The harvest loss explains about half of the rise; monthly weather models almost none of it.", note))
    s.append(Spacer(1, 2))
    s.append(P("<b>2026/27:</b> a record El Niño, ONI 2.73 in October 2026 (previous record 2.59, December 2015). If early 2027 is as hot "
               "as past strong El Niños (about 24 more days ≥ 35 °C): harvest ≈ −8%, cocoa price ≈ +10%. A scenario, not a forecast.", note))

    s.append(P("Data: nine public datasets, monthly, Jan 1990 – Oct 2026", h2))
    s.append(table([
        ["Dataset", "Source", "Frequency", "What we use / role"],
        ["Commodity prices (Pink Sheet)", "World Bank", "Monthly", "Cocoa US$/kg = outcome; Brent oil = control"],
        ["ERA5 reanalysis", "ECMWF, via Open-Meteo API", "Daily → monthly", "Rain, temperature at Daloa (CIV) and Kumasi (GHA)"],
        ["ONI and RONI", "NOAA Climate Prediction Center", "Monthly", "El Niño / La Niña strength"],
        ["GISTEMP v4", "NASA GISS", "Monthly", "Global temperature anomaly (warming trend)"],
        ["CPI all items · CPI candy · PPI chocolate", "US Bureau of Labor Statistics", "Monthly", "Deflator; shop and maker chocolate prices"],
        ["Commitments of Traders", "CFTC", "Weekly → monthly", "Hedge-fund cocoa positions, from 2006"],
        ["Crops production (QCL)", "FAOSTAT", "Yearly", "Cocoa production, area, yield per country"],
        ["Exchange rates", "US Federal Reserve, via FRED", "Monthly", "Dollar–euro check of harvest → price, from 1999"],
    ], [W * 0.27, W * 0.235, W * 0.135, W * 0.36]))
    s.append(Spacer(1, 4))
    s.append(P("<b>Pipeline:</b> collect (raw → pre_processed, values untouched) → clean (cleaning.ipynb → data/cleaned; gaps kept empty) → "
               "prepare (00_prepare: real prices, % changes, lag blocks, cocoa seasons → data/analysis) → analyse (01 describe · 02 explain · "
               "03 predict · 04 case study · 05 causal · 06 dollar check · 07 season forecast · 08 extreme seasons).", note))

    s.append(P("Theory and methods", h2))
    sub_t = lambda a, b: f"{a}<sub>{b}</sub>"
    s.append(table([
        ["Concept / method", "What it is", "Why we use it here"],
        ["Real prices · log change", f"Price ÷ US CPI (Oct 2026 $); 100 · (ln {sub_t('P', 't')} − ln {sub_t('P', 't−1')}) ≈ % change",
         "Removes inflation; changes avoid spurious trend correlation"],
        ["Weather anomaly", "Value − 1991–2020 average for that calendar month", "Removes the normal seasonal cycle"],
        ["ENSO (El Niño, ONI)", "Pacific sea-surface temperature anomaly, °C; ≥ 0.5 = El Niño",
         "Shifts West African rain and heat; used with a 2-month lag (published late)"],
        ["Cocoa season", "Oct S – Sep S+1; weather window Apr S – Mar S+1", "FAO’s ‘year’ = different seasons for CIV and GHA (checked vs ICCO)"],
        ["OLS with lags · robust errors", f"Y = a + Σ {sub_t('b', 'k')} · {sub_t('X', 't−k')} (3-month lag blocks); HC1 / Newey–West HAC",
         "Size, sign and delay of each effect; valid inference"],
        ["Granger causality test", "Joint Wald test: do weather lags add information beyond past prices?", "Tests ‘weather helps predict price’"],
        ["Distributed lag pass-through", f"Σ {sub_t('b', '0..h')} of cocoa changes on chocolate price changes", "How much and how fast cocoa reaches chocolate"],
        ["Gradient boosting · importance", "Shallow trees, each fixing the last one’s errors (Huber loss); permutation importance",
         "Flexible, non-linear forecast check; which inputs matter"],
        ["Walk-forward CV · Diebold–Mariano", "Train on earlier years only, test the next (months 2005–2026; seasons 2001/02–2023/24); "
         "test of equal forecast errors vs the average of past changes", "True out-of-sample test; is a model better than nothing?"],
        ["Event seasons", "Production vs the season before, in seasons with 20+ days ≥ 35 °C, 150+ mm less rain or ONI ≥ 0.5",
         "Extremes, not averages: what a straight-line rain term misses"],
        ["Natural experiment · reduced form", "Weather is not caused by the economy; regress outcomes directly on it",
         "Causal effect of weather (no reverse causality)"],
        ["Placebo tests", "Future weather (season S+2, next 12 months) must show no effect", "Rules out spurious correlation; all pass"],
        ["Instrumental variables", "2SLS / LIML: harvest instrumented by heat and rain; first-stage F; Anderson–Rubin test",
         "Causal harvest → price effect; honest about weak instruments"],
        ["Local projections (Jordà)", "Price change at h = 0…24 months regressed on an El Niño or heat shock",
         "Month-by-month causal response to weather shocks"],
    ], [W * 0.2, W * 0.45, W * 0.35]))
    s.append(Spacer(1, 6))
    s.append(P("<b>Tools:</b> Python 3.9 · pandas · statsmodels · linearmodels · scikit-learn · matplotlib · Jupyter/Colab. <b>Limits:</b> one "
               "weather point per country; ~30 seasons; FAO figures partly unofficial; weak instruments; US chocolate prices only. "
               "<b>Repo:</b> github.com/xiendou/team24_project_lab (data, notebooks, decision log, chart scripts for the talk in docs/presentation).", foot))

    def top_bar(canvas, _doc):
        canvas.saveState()
        canvas.setFillColor(RUST)
        canvas.rect(0, A4[1] - 6, A4[0], 6, stroke=0, fill=1)
        canvas.restoreState()

    doc.build(s, onFirstPage=top_bar, onLaterPages=top_bar)
    print("written", OUT)


if __name__ == "__main__":
    build()
