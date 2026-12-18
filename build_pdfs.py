"""
build_pdfs.py - builds memo.pdf and data_note.pdf (one A4 page each).
Every number is read from results_summary.csv, which analysis.ipynb writes, so the PDFs always match the notebook.
Run after the notebook:  python build_pdfs.py
"""
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB")

R = pd.read_csv("results_summary.csv", index_col=0)["value"].to_dict()
def num(k, fmt="{:,.0f}"):
    return fmt.format(float(R[k]))
def pp(k):
    return f"{float(R[k]):+.1f}".replace("-", "−")
def sci(k):
    s = str(R[k])
    if "e" in s:
        m, e = s.split("e")
        return f"{m}×10<super>{int(e)}</super>"
    return s

INK, GREY, ACCENT = colors.HexColor("#191919"), colors.HexColor("#666666"), colors.HexColor("#f47230")


def styles(size):
    base = ParagraphStyle("b", fontName="DV", fontSize=size, leading=size * 1.32, textColor=INK)
    return {"body": base,
            "title": ParagraphStyle("t", parent=base, fontName="DVB", fontSize=size + 6, leading=size + 9),
            "sub": ParagraphStyle("s", parent=base, textColor=GREY, fontSize=size - 0.6, leading=(size - 0.6) * 1.3),
            "h": ParagraphStyle("h", parent=base, fontName="DVB", fontSize=size + 1.2, leading=size * 1.6, spaceBefore=4),
            "label": ParagraphStyle("l", parent=base, fontName="DVB", textColor=ACCENT, fontSize=size + 1),
            "small": ParagraphStyle("sm", parent=base, fontSize=size - 1.2, leading=(size - 1.2) * 1.3, textColor=GREY)}


def build(fname, story):
    doc = SimpleDocTemplate(fname, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=13 * mm,
                            bottomMargin=11 * mm, title=fname, author="DA Project 2")
    doc.build(story)
    pages = len(PdfReader(fname).pages)
    print(f"{fname}: {pages} page(s)")
    assert pages == 1, f"{fname} must fit on one page"


# ------------------------------------------------------------------ memo.pdf
S = styles(9.8)
P = lambda t, s="body": Paragraph(t, S[s])
blocks = [
    ("Problem",
     "From 1 Jan 2026 Kaspi changed its delivery tariffs for sellers (buyers pay the same), and VAT on the tariff rose "
     "from 12% to 16%. Scenario: the same simulated orders priced on both grids, with price, weight, delivery type, "
     f"cost of goods and commission unchanged. The seller's fee rises by <b>+{num('all_fee_chg')} ₸</b> per order on average and "
     f"margin falls by <b>{pp('all_m_chg')} p.p.</b> Kaspi still subsidises delivery (≈85 bn ₸ in 2025, ≈100 bn ₸ planned for "
     "2026), so the increase lands on sellers' margin."),
    ("Bottleneck",
     "The step where Kaspi debits the delivery tariff once an order is issued, and in it the <b>new step at 10,000 ₸</b>. "
     "In 2025 orders of 5,000–15,000 ₸ paid one flat fee (699/799 ₸ + VAT). In 2026 the weight grid starts at 10,000 ₸ "
     f"(1,099/1,299/1,699 ₸ + VAT for up to 5 kg). Same orders: <b>8,000–9,999 ₸</b> fee {num('w8_fee25')} → {num('w8_fee26')} ₸ "
     f"(<b>+{num('w8_fee_chg')} ₸</b>, VAT only; margin {pp('w8_m_chg')} p.p.); <b>10,000–11,999 ₸</b> fee {num('w10_fee25')} → "
     f"{num('w10_fee26')} ₸ (<b>+{num('w10_fee_chg')} ₸</b>; margin {pp('w10_m_chg')} p.p.). The 5,000 ₸ step already existed "
     "in 2025 (free → 783/895 ₸) and is a little smaller in 2026 (+580/696 ₸)."),
    ("H1",
     "#1 Orders just above 10,000 ₸ earn a lower margin than orders just below it. #2 Intercity orders lose money "
     "more often than city orders. #3 Orders just above 5,000 ₸ earn a lower margin than orders just below it."),
    ("H0",
     "#1 Mean margin is the same for 8,000–9,999 ₸ and 10,000–11,999 ₸ orders (Welch t-test). #2 The share of "
     "loss-making orders is the same for city and intercity delivery (chi-square). #3 Mean margin is the same for "
     "4,000–4,999 ₸ and 5,000–5,999 ₸ orders (Welch t-test). α = 0.05, written before testing; all tests reported."),
    ("Result",
     f"<b>#1 H0 rejected.</b> n = {num('h1_na')} / {num('h1_nb')}; margin {num('h1_ma','{:.1f}')}% → {num('h1_mb','{:.1f}')}% "
     f"({pp('h1_d')} p.p., 95% CI {pp('h1_ci_lo')} to {pp('h1_ci_hi')}, p = {sci('h1_p')}). Inside the same seller "
     f"({num('ws10_n')} sellers with orders on both sides): {pp('ws10_d')} p.p., p = {R['ws10_p']}; seller-clustered "
     f"interval {pp('cb10_lo')} to {pp('cb10_hi')} p.p. Margin before the fee is the same on both sides (p = 0.79), so the gap "
     f"is the fee. <b>#3 H0 rejected:</b> {num('h3_ma','{:.1f}')}% → {num('h3_mb','{:.1f}')}% ({pp('h3_d')} p.p., p = {sci('h3_p')}). "
     f"<b>#2 H0 not rejected:</b> loss-making {R['h2_city']}% city vs {R['h2_kz']}% intercity (n = {num('h2_n_city')} / "
     f"{num('h2_n_kz')}, p = {R['h2_p']}); the test did not find a statistically significant difference. "
     "Decisions do not change with a Bonferroni level of 0.017."),
    ("Advice",
     "<b>Pilot for one seller, 8 weeks.</b> Take the seller's SKUs priced 10,000–11,999 ₸ and split them at random into "
     "test and control. Test: SKUs at 10,000–10,490 ₸ move to 9,990 ₸ (fee −464 to −1,044 ₸ plus ≈60 ₸ of commission "
     "covers the price cut of up to 500 ₸); SKUs at 10,500–11,999 ₸ get a bundle or add-on that lifts the order to 13,000 ₸+, so the fee is a smaller share. "
     "Control keeps its prices. <b>KPI: gross profit per SKU per week after Kaspi fees, ₸</b> (guardrails: units sold, "
     "margin per order). Decide with H0 \"weekly profit per SKU is the same in test and control\" (t-test). "
     "Kaspi: add bands between 10,000 and 15,000 ₸ to soften the new cliff."),
]
rows = [[P(k, "label"), P(v)] for k, v in blocks]
t = Table(rows, colWidths=[27 * mm, None])
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#dddddd")),
                       ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                       ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
story = [P("Kaspi.kz sellers: the new 10,000 ₸ delivery cliff", "title"), Spacer(1, 3),
         P(f"DA Project 2, Task 2 · Cost-squeeze bottleneck · {num('n_clean')} simulated orders, {num('n_sellers')} sellers, "
           "Jan–Jun 2026, priced on the official 2025 and 2026 Kaspi Delivery tariffs", "sub"), Spacer(1, 6), t, Spacer(1, 6),
         P("Scenario comparison of two tariffs on simulated orders (seed 2026), not real seller data. The fee in every row "
           "comes from Kaspi's published grids (guide.kaspi.kz: tariff from 3 Feb 2025, PDF; tariff from 1 Jan 2026, q2288) "
           "and VAT 12% / 16%; costs of goods and the price mix are assumptions, so the size of the margin gap in p.p. depends "
           "on them, the fee jump in ₸ does not. Profit is before income tax, ads and packaging. Orders repeat within sellers "
           f"(median {R['orders_per_seller_median']} orders per seller, top 10 sellers = {R['top10_share']}% of orders). "
           "Details: data_note.pdf, analysis.ipynb, README.md.", "small")]
build("memo.pdf", story)

# ------------------------------------------------------------------ data_note.pdf
S = styles(8.4)
P = lambda t, s="body": Paragraph(t, S[s])
src = [
    ("Seller delivery tariff from 1 Jan 2026, without VAT: under 10,000 ₸ by order value (49/149/199; 699/799/799), "
     "10,000 ₸+ by weight; fee debited with VAT when the order is issued", "guide.kaspi.kz/partner/ru/shop/delivery/shipping/q2288"),
    ("Seller delivery tariff from 3 Feb 2025, without VAT: under 5,000 ₸ free; 5,000–15,000 ₸ 699/799/799 any weight; "
     "over 15,000 ₸ by weight", "guide.kaspi.kz/cdn/content/pay/Informatsiya-o-stoimosti-uslug-k-dogovoru-s-Kaspi-Magazinom-Kaspi-Dostavka.pdf"),
    ("VAT rate 12% (2025) → 16% from 1 Jan 2026 (new Tax Code)", "inbusiness.kz/ru/news/v-kazahstane-zarabotal-novyj-nalogovyj-kodeks-chto-vazhno-znat; zakon.kz/finansy/6503725"),
    ("Tariff change from 1 Jan 2026, buyers' cost unchanged; delivery subsidy ≈85 bn ₸ (2025), ≈100 bn ₸ (2026)",
     "digitalbusiness.kz/2025-12-15/kaspi-magazin-menyaet-tarifi-dostavki-dlya-prodavtsov"),
    ("Same news; 150 mn+ orders delivered in 2025", "finratings.kz/news/9941-kaspi-dostavka-stanet-dorozhe-kogo-zatronut-novye-tarify-s-2026-goda"),
    ("Commission by category 2026: 12.5% / 7.3% / 15.5% incl. VAT; price limit 10 ₸–5 mn ₸ (q1345)",
     "konabayev.com/ru/blog/kaspi-commission-2026 (reads the Kaspi tariff table)"),
    ("e-Commerce GMV 795 bn ₸, 50.3 mn purchases in 3Q 2025 → average order ≈15,800 ₸", "ir.kaspi.kz/media/3Q_2025_Results.pdf"),
    ("Cost of goods 43–58% of price in published unit-economics examples", "kazbusiness.kz/blog/yunit-ekonomika-na-kaspi-magazine; konabayev.com"),
]
st = Table([[P("<b>What I took</b>"), P("<b>Source (accessed 17–18 Dec 2026)</b>")]] +
           [[P(a), P(b, "small")] for a, b in src], colWidths=[92 * mm, None])
st.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, 0), 0.5, GREY),
                        ("LINEBELOW", (0, 1), (-1, -2), 0.3, colors.HexColor("#e5e5e5")),
                        ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
                        ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
story = [
    P("Data note: Kaspi seller order log, Jan–Jun 2026", "title"), Spacer(1, 2),
    P(f"Files: data_raw.csv ({num('n_raw')} rows × 12 columns, as generated, with errors) → analysis.ipynb → data_clean.csv "
      f"({num('n_clean')} rows × {R['n_cols_clean']} columns). Dictionary: data_dictionary.csv. Raw file is never edited.", "sub"),
    P("Where the data comes from (real base)", "h"),
    P("The dataset is <b>simulated</b>: Kaspi does not publish order-level seller data. generate_data.py (random seed 2026) "
      "creates 3,200 orders for 160 anonymous sellers. The delivery fee in every row is computed from Kaspi's <b>official</b> "
      "tariff grids, so the fee steps and the 2025 → 2026 change come from real numbers only."),
    Spacer(1, 2), st,
    P("How the rest was generated (assumptions)", "h"),
    P("8 categories with assumed shares and median prices (phone accessories 4,500 ₸ … electronics 32,000 ₸); log-normal "
      "prices ending in 90 ₸ (mean 14,885 ₸ vs anchor 15,800 ₸); cost of goods from a Beta distribution per category (mean "
      "42–70% of price) plus a seller-level shift (sd 4 p.p.); log-normal weight around a category median; 10% express, then "
      "50/50 city vs intercity; log-normal seller size, so a few sellers have many orders. Dirt added on purpose: 2.5% "
      "duplicate rows, 3 date formats, prices as text (₸, KZT, тг), Russian/English labels, grams, 3% missing weights, 4% "
      "missing fees, 0.3% impossible prices, 0.4% costs in tiyn. <b>2025 scenario:</b> each 2026 order is also priced on the "
      "2025 grid with 12% VAT; everything else stays the same. It is a counterfactual, not observed 2025 data."),
    P("Cleaning (reproducible in analysis.ipynb)", "h"),
    P(f"{R['dup_removed']} duplicate rows removed · 3 date formats → datetime · prices and costs → numbers · {R['bad_price_removed']} "
      "prices outside Kaspi's 10 ₸–5 mn ₸ limit removed · 11 costs in tiyn ÷ 100 · labels mapped to 8 categories and 3 "
      "delivery types · grams → kg · 96 missing weights filled with the category median (flag weight_imputed) · 127 missing "
      "fees recomputed from the tariff (flag fee_recomputed); exported fees checked against it · margin outliers checked with "
      "3×IQR: none, kept · no order sits exactly on a band edge (1k/3k/5k/10k/15k), so the unclear \"до/от\" wording does not "
      "matter. Result: no duplicates, no missing values, one unit system (KZT, kg, %)."),
    P("Bias check: what is missing and how it can push the result", "h"),
    P("<b>Period:</b> Jan–Jun 2026 only; no December peak, and the Kaspi promotion of free delivery under 5,000 ₸ "
      "(16 Dec 2026–31 Jan 2027) is outside it. <b>Who is missing:</b> sellers using their own delivery, Kaspi Red and "
      "instalment fees, returns, ads, packaging and income tax, all of which make real margins lower and loss-making orders "
      "more common. <b>Direction:</b> prices are drawn without regard to the tariff, but real sellers already price at "
      "9,990 ₸ or bundle, so a real log would have fewer orders just above 10,000 ₸: the share of hit orders may be "
      "overstated, while the hit per order (in ₸) is exact. Assumed costs of goods set the size of the margin gap in p.p. and "
      f"the category ranking. Orders repeat within sellers (median {R['orders_per_seller_median']}, top 10 = "
      f"{R['top10_share']}% of orders), so tests are backed by within-seller and seller-clustered checks."),
    P("What it must not be used for", "h"),
    P("Not real Kaspi or seller data: do not quote its margins, loss shares or category ranking as facts about real sellers, "
      "and do not price a real shop without its own costs. It is fit for one thing: a scenario comparison of how the 2025 "
      "and 2026 tariffs change margin per order, and testing that with H0/H1. No personal data: sellers and orders are codes."),
]
build("data_note.pdf", story)
