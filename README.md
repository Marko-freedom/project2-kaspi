# Kaspi.kz sellers: the new 10,000 ₸ delivery cliff

**DA Project 2, Task 2.** A B2B bottleneck case built on public data: problem → bottleneck → H1 → H0 → data → test → advice.

## In one minute

| | |
|---|---|
| **Problem** | From 1 Jan 2026 Kaspi changed its delivery tariffs for sellers (buyers pay the same), and VAT on the tariff rose from 12% to 16%. I priced the same 3,191 simulated orders on both grids. The seller's fee rises by **+237 ₸ per order** on average, and margin falls by **−2.6 p.p.** |
| **Bottleneck** | The step where Kaspi debits the delivery tariff once an order is *issued*, and in it the **new step at 10,000 ₸**. In 2025, orders of 5,000–15,000 ₸ paid one flat fee. In 2026 the weight-based grid starts at 10,000 ₸. |
| **Tariff scenario** | 8,000–9,999 ₸: fee 849 → 880 ₸ (**+30 ₸**, VAT only), margin −0.3 p.p. · 10,000–11,999 ₸: fee 842 → 1,470 ₸ (**+628 ₸**), margin −5.6 p.p. |
| **H0 #1** (t-test) | Mean margin is the same for 8,000–9,999 ₸ and 10,000–11,999 ₸ orders → **rejected**: n = 376 / 298, 25.0% → 21.6% (−3.4 p.p.), p = 3.6×10⁻⁵ |
| **H0 #2** (chi-square) | The share of loss-making orders is the same for city and intercity delivery → **not rejected**: 0.8% vs 1.1%, n = 1,418 / 1,424, p = 0.45 |
| **H0 #3** (t-test) | Mean margin is the same for 4,000–4,999 ₸ and 5,000–5,999 ₸ orders → **rejected**: n = 238 / 227, 31.0% → 20.2% (−10.8 p.p.), p = 1.4×10⁻²⁶ |
| **Advice** | An 8-week randomised pilot on the seller's SKUs priced 10,000–11,999 ₸: reprice 10,000–10,490 ₸ SKUs to 9,990 ₸ and bundle the rest so the order reaches 13,000 ₸+. KPI: gross profit per SKU per week after Kaspi fees. |

Full one-page answer: [`memo.pdf`](memo.pdf). Data sources and limits: [`data_note.pdf`](data_note.pdf).

![margin and fee change by price band](fig_margin_by_band.png)

## 1. Problem, with public evidence

**Problem (what hurts):** each Kaspi order costs the seller more in 2026 than in 2025, while the buyer pays the same. Kaspi still subsidises delivery, so the extra cost lands on the seller's margin.
**What I want to find:** which orders (price band, category, delivery type) lose the biggest share of profit per order in Jan–Jun 2026, compared with the same orders priced on the 2025 tariff.

| # | Source | Fact it confirms |
|---|---|---|
| 1 | Kaspi Guide, [delivery tariff from 1 Jan 2026 (q2288)](https://guide.kaspi.kz/partner/ru/shop/delivery/shipping/q2288) | The 2026 grid. Under 10,000 ₸ the fee goes by order value (49 / 149 / 199 / 699–799 ₸). From 10,000 ₸ it goes by weight (1,099 / 1,299 / 1,699 ₸ up to 5 kg). Prices exclude VAT. The fee is debited with VAT once the order is *issued*. |
| 2 | Kaspi Guide, [tariff from 3 Feb 2025 (PDF)](https://guide.kaspi.kz/cdn/content/pay/Informatsiya-o-stoimosti-uslug-k-dogovoru-s-Kaspi-Magazinom-Kaspi-Dostavka.pdf?ri=d7585bf3-d059-4a93-a78a-6af873f823b6) | The 2025 grid. Under 5,000 ₸: free. 5,000–15,000 ₸: 699 / 799 / 799 ₸ whatever the weight. Over 15,000 ₸: by weight. So in 2025 there was **no step at 10,000 ₸**. |
| 3 | Digital Business, [15 Dec 2025](https://digitalbusiness.kz/2025-12-15/kaspi-magazin-menyaet-tarifi-dostavki-dlya-prodavtsov/) | Seller tariffs change from 1 Jan 2026 and buyers' cost stays the same. The delivery subsidy was ≈85 bn ₸ in 2025, and ≈100 bn ₸ is planned for 2026. |
| 4 | Finratings, [Kaspi delivery gets more expensive](https://finratings.kz/news/9941-kaspi-dostavka-stanet-dorozhe-kogo-zatronut-novye-tarify-s-2026-goda/) | Independent report of the same change. 150 mn+ orders were delivered in 2025, so the scale is large. |
| 5 | Inbusiness, [new Tax Code in force](https://inbusiness.kz/ru/news/v-kazahstane-zarabotal-novyj-nalogovyj-kodeks-chto-vazhno-znat); Zakon.kz, [VAT 16%](https://www.zakon.kz/finansy/6503725-kazakhstan-s-nds-16-nalogovobyudzhetnyy-razvorot.html) | The basic VAT rate rose from 12% to 16% on 1 Jan 2026. It is added on top of Kaspi's tariff. |

### What changed at each step (fee with VAT, parcel up to 5 kg)

| Step | 2025 jump (VAT 12%) | 2026 jump (VAT 16%) | What changed |
|---|---|---|---|
| 5,000 ₸ | free → 783 / 895 ₸ | 231 → 811 / 927 ₸ (+580 / +696) | The step **already existed** and is a bit smaller in 2026. Orders under 5,000 ₸ now pay 57–231 ₸. |
| **10,000 ₸** | **no step** (flat 783 / 895 ₸) | 811 / 927 → 1,275 / 1,507 / 1,971 ₸ (+464 / +580 / +1,044) | **A new step.** The weight grid moved down from 15,000 ₸ to 10,000 ₸. |
| 15,000 ₸ | 783 / 895 → 895 / 1,455 / 1,679 ₸ | no step | This step disappeared because it moved to 10,000 ₸. |

(city / intercity / express; the full table is in `analysis.ipynb`, section 3)

## 2. Process map and bottleneck

```mermaid
flowchart LR
    A["Buyer places order<br/>(price P)"] --> B["Seller packs and hands<br/>to Kaspi Delivery"]
    B --> C["Courier / Postomat<br/>status: Issued"]
    C --> D["Kaspi debits delivery tariff<br/>+ VAT (and commission)"]
    D --> E["Seller margin =<br/>P − cost − commission − fee"]
    style D fill:#f47230,color:#ffffff,stroke:#b34d17,stroke-width:3px
```

**Bottleneck: the tariff debit (orange).** This is a *cost-squeeze* bottleneck from the brief's list ("one cost line eats the margin"). Orders don't pile up here. Instead, this is the single step where most of the margin change happens. Buyer prices don't change, and in the scenario commission and cost of goods are held fixed. The delivery tariff is the line that moved, and it moved most sharply at 10,000 ₸.

### Possible reasons for lower margin (they don't overlap: each one hits a different term of the profit formula)

1. **Tariff structure: the new 10,000 ₸ step.** The weight grid now starts at 10,000 ₸ instead of 15,000 ₸, so orders of 10,000–14,999 ₸ pay +628 to +641 ₸ more. *(delivery fee, depends on order value)*
2. **VAT on the tariff rose from 12% to 16%.** This adds about +28 to +32 ₸ to every 699 / 799 ₸ fee. *(delivery fee, the same on every order)*
3. **Higher cost of goods** from supplier prices, exchange rate or import costs. *(cost line)*
4. **Lower selling prices** from discounts, price competition or promotions. *(price line)*

**Why I check reason 1 first:**
- It is the largest change per order: +628 ₸, against +30 ₸ just below the step and +210 ₸ for orders under 5,000 ₸.
- It is new, so it hits one clearly defined group of orders, which can be compared with a neighbour group.
- It can be measured from Kaspi's official public grids alone. Reasons 3 and 4 need private seller data.
- A seller can act on it directly, through price or bundling. Nobody can act on VAT.

## 3. Hypotheses and results

α = 0.05, written before testing; every test run is reported. All three decisions hold at a Bonferroni level of 0.05 / 3 = 0.017.

| H0 (tested) | Groups (n) | Effect | p | Decision |
|---|---|---|---|---|
| #1 Mean margin is the same for 8,000–9,999 ₸ and 10,000–11,999 ₸ | 376 / 298 | 25.0% → 21.6%, **−3.4 p.p.** (95% CI −5.0 to −1.8) | 3.6×10⁻⁵ | H0 rejected |
| #2 The share of loss-making orders is the same for city and intercity | 1,418 / 1,424 | 0.8% vs 1.1% | 0.45 (Fisher 0.44) | H0 not rejected |
| #3 Mean margin is the same for 4,000–4,999 ₸ and 5,000–5,999 ₸ | 238 / 227 | 31.0% → 20.2%, **−10.8 p.p.** | 1.4×10⁻²⁶ | H0 rejected |

**City vs intercity (#2):** the test did not find a statistically significant difference in the share of loss-making orders. Only about 1% of orders lose money, so the test can detect only large gaps. That is "no evidence of a difference", not proof that there is none.

**Robustness checks**

* **Margin before the fee** (price − cost − commission) is the same on both sides of each step: 34.6% vs 34.8% (p = 0.79) and 35.9% vs 35.6% (p = 0.73). So the gap comes from the fee, not from a different product mix.
* **Within one seller.** Only sellers with orders on both sides of a step are kept, and their own mean margins are compared (paired t-test and Wilcoxon).
  * 10,000 ₸ step: 83 sellers, **−2.7 p.p.**, lower above the step for 47 of 83, p = 0.0053 (Wilcoxon 0.023).
  * 5,000 ₸ step: 60 sellers, −10.7 p.p., lower for 57 of 60, p = 2.7×10⁻¹⁴.
* **Seller-clustered bootstrap** (whole sellers resampled 2,000 times): 95% interval −5.0 to −1.8 p.p. at 10,000 ₸ and −12.7 to −9.1 p.p. at 5,000 ₸.

**What limits these conclusions**

* *Simulation.* The fee in each row comes from the public tariff, so a gap at the step is partly built in. The tests show that the step is large enough to move mean margin **under the assumed costs and price mix**. The fee jump in ₸ is exact. The gap in p.p. depends on the assumptions.
* *Pricing behaviour.* Prices are drawn without regard to the tariff. Real sellers already price at 9,990 ₸, so a real log would have fewer orders just above the step.
* *Repeated orders.* The median seller has 13 orders, and the top 10 sellers account for 30% of all orders. Orders from one seller are not independent. The within-seller and clustered checks deal with this for #1 and #3. Test #2 treats orders as independent, which can only make its p-value too small, and H0 is kept anyway.
* *2025 side.* It is the price of the same 2026 orders on the 2025 grid (a counterfactual), not observed 2025 data.

## 4. Advice

**For the seller (exploit the constraint at no cost): an 8-week pilot.**
* Take all SKUs priced 10,000–11,999 ₸ and split them at random into test and control.
* Test, SKUs at 10,000–10,490 ₸: move them to 9,990 ₸. The fee drops by 464–1,044 ₸ and commission by about 60 ₸, which covers a price cut of up to 500 ₸.
* Test, SKUs at 10,500–11,999 ₸: add a bundle or add-on that lifts the order to 13,000 ₸+, so the fee becomes a smaller share of the order.
* **KPI:** gross profit per SKU per week after Kaspi fees, in ₸. Guardrails: units sold and margin per order.
* Decide with H0 "weekly profit per SKU is the same in test and control".

**For Kaspi (elevate):** add intermediate bands between 10,000 and 15,000 ₸, so the new cliff doesn't push sellers to reprice around it.

## Files

```
project2-kaspi/
├── data_raw.csv          # simulated order log as generated, with errors (3,280 rows × 12 columns); never edited
├── data_clean.csv        # clean data (3,191 rows × 26 columns), incl. the 2025-tariff scenario columns
├── data_dictionary.csv   # every column: meaning, type, unit, allowed range, missing-value handling
├── analysis.ipynb        # cleaning, tariff scenario, hypothesis tests, robustness (already run, outputs saved)
├── results_summary.csv   # every number used in README / memo / data note, written by the notebook
├── generate_data.py      # how data_raw.csv was simulated (seed 2026)
├── build_pdfs.py         # builds memo.pdf and data_note.pdf from results_summary.csv
├── data_note.pdf         # sources, assumptions, cleaning, bias check, what not to use it for
├── memo.pdf              # 1 page: problem, bottleneck, H1, H0, result, advice
└── fig_margin_by_band.png
```

## Data

The data is simulated, because Kaspi does not publish order-level seller data. Its real base is the official 2025 and 2026 tariff grids (sources 1–2), VAT 12% / 16% (source 5), Kaspi's 2026 commission table ([konabayev.com](https://konabayev.com/ru/blog/kaspi-commission-2026/)) and Kaspi's average e-commerce order of about 15,800 ₸ ([3Q 2025 results](https://ir.kaspi.kz/media/3Q_2025_Results.pdf)). The delivery fee in every row is the real public tariff, so the step effect and the 2025 → 2026 change come from real numbers only. All assumptions are listed in `data_note.pdf`. There is no personal data: sellers and orders are codes.

## Reproduce

```bash
pip install pandas numpy scipy matplotlib jupyter reportlab pypdf
python generate_data.py                                         # recreates data_raw.csv (byte-identical)
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb   # data_clean.csv, figure, results_summary.csv
python build_pdfs.py                                            # memo.pdf, data_note.pdf (checks 1 page each)
```
