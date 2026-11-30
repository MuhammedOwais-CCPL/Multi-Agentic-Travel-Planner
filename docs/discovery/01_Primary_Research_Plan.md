# Primary Research Plan — AI Multi-Agent Travel Planner

**Document ID:** DISC-001
**Version:** 1.0
**Status:** Ready to field (instruments complete; data collection pending)
**Owner:** AI Travel Planner Team
**Last Updated:** 2026-07-08

---

## ⚠️ Honesty Statement (read first)

This document contains **research instruments** — the screener, survey, and
interview guide you will run yourself. It does **not** contain fabricated
survey responses or invented interviewees.

Per Golden Rule #1 (*never fabricate data*), no primary respondent data is
recorded here until you actually collect it. The qualitative "voice of
customer" evidence used in the problem statement comes from **real, publicly
posted reviews and forum threads** (App Store, Google Play, Trustpilot, G2,
Reddit) — these are cited with sources in `03_Voice_of_Customer.md`. That is
authentic user voice, but it is *found* data, not *elicited* data. To close
that gap, run the instruments below.

---

## 1. Research Objective

Answer four questions with primary evidence before committing further build effort:

1. **Pain reality** — Is trip planning actually painful enough that people would
   change tools? How much time/effort does it really cost *our* target users?
2. **Current behavior** — What do people use today (Google Docs, ChatGPT,
   Wanderlog, a travel agent, nothing) and where exactly does it break down?
3. **AI trust** — Would they trust an AI to plan a real trip they pay for? What
   would it take to earn that trust?
4. **Willingness** — Would they use / pay for a planner that fixes the top pains?
   What is the wedge (the one job they'd hire it for first)?

**Decision this research informs:** whether the current Product Charter problem
statement (PROD-001, lines 42–50) survives contact with real users, and which
of the platform's differentiators map to a real, felt pain vs. an engineering
nice-to-have.

---

## 2. Target Segments & Sampling Plan

Sample from the Charter's primary users, but do **not** treat them as one group —
their pains differ. Target the following, quota-sampled:

| Segment | Target n (survey) | Target n (interview) | Why they matter |
|---|---|---|---|
| Independent leisure travelers (25–45) | 40 | 5 | Core wedge; plan their own multi-day trips |
| Students / budget travelers (18–26) | 25 | 3 | Most price-sensitive; heavy ChatGPT users |
| Families with children | 20 | 3 | Highest planning complexity & constraints |
| Frequent/business travelers | 15 | 2 | Time-poor; value automation & memory |
| First-time international travelers | 20 | 2 | Highest anxiety & information overload |

**Total target:** ~120 survey responses (min. viable: 60), ~15 interviews
(min. viable: 8 — saturation usually appears by 6–8 in a single segment).

**Screening rule:** respondents must have planned at least one leisure trip
(2+ nights, booked themselves) in the last 18 months. Screen *out* people whose
last trip was fully booked by an agent or employer.

---

## 3. Recruitment Channels (zero/low cost)

Aligned with the project's zero-cost constraint:

- **Reddit:** r/travel, r/solotravel, r/backpacking, r/TravelHacks, r/Shoestring
  (post surveys where subreddit rules allow; otherwise recruit interviewees via
  comment/DM). Follow each sub's self-promo rules.
- **Personal & university networks** (matches student/family segments).
- **Facebook travel groups** and Discord travel servers.
- **Existing waitlist / beta list**, if any.
- **Guerrilla intercept:** short in-person/DM interviews with 5–10 travelers.

Offer a small incentive if budget allows (e.g., a $10 gift card raffle) — raises
response quality, not required.

---

## 4. Method Mix

1. **Quantitative survey** (Google Forms / Tally — both free, no card) to size the
   pains and behaviors → Section 5.
2. **Qualitative interviews** (30 min, video or voice) to understand *why* and
   uncover non-obvious pains → Section 6.
3. **Competitive teardown task** (optional, in-interview): ask 3–4 interviewees to
   plan a real weekend trip using ChatGPT or Wanderlog while thinking aloud;
   record where they get stuck. This is the single highest-signal activity.

Analyze qualitative data with **affinity mapping** → themes → JTBD statements.

---

## 5. Survey Questionnaire (ready to paste into Google Forms / Tally)

> Intro copy: *"We're researching how people plan trips. 4–5 minutes, anonymous.
> No product is being sold. Thank you!"*

### A. Screener
1. Have you planned a leisure trip (2+ nights) that you booked yourself in the
   last 18 months? *(Yes / No → if No, end)*
2. How many leisure trips do you take per year? *(0 / 1 / 2–3 / 4+)*

### B. Current behavior
3. Think about your **most recent** trip. Roughly how much total time did you
   spend planning it (researching + comparing + booking)?
   *(<1h / 1–3h / 3–6h / 6–10h / 10–20h / 20h+)*
4. How many different websites/apps did you use to plan it?
   *(1 / 2–3 / 4–6 / 7–10 / 10+)*
5. Which tools did you use? *(multi-select: Google Search, Google Maps/Travel,
   Booking.com, Airbnb, Skyscanner/Kayak, Expedia, TripAdvisor, Wanderlog,
   ChatGPT/Gemini/Copilot, a spreadsheet/Google Doc, Instagram/TikTok/YouTube,
   a blog, a travel agent, friends/family, other)*
6. Have you ever used an AI chatbot (ChatGPT, Gemini, etc.) to help plan a trip?
   *(Yes, and it helped a lot / Yes, but results were mediocre / Yes, and I
   stopped trusting it / No, never)*

### C. Pain (Likert 1–5, Strongly disagree → Strongly agree)
7. Planning a trip is stressful/overwhelming.
8. I waste a lot of time jumping between different sites.
9. It's hard to keep track of everything (flights, hotels, activities, budget).
10. I worry I'm missing a better option or a better price.
11. It's hard to build an itinerary that fits my budget.
12. Generic recommendations don't fit what I actually like.
13. I often abandon planning and just wing it or postpone the trip.

### D. AI trust & value
14. Would you trust an AI to plan a full trip you then book and pay for?
    *(Definitely / Probably / Unsure / Probably not / Definitely not)*
15. What would make you trust it more? *(multi-select: shows why it recommends
    things / uses real up-to-date prices & availability / stays within my budget /
    remembers my preferences / lets me edit easily / has reviews/ratings /
    a human I can fall back on / nothing would)*
16. If a tool could plan a personalized, budget-fitting trip in one place, how
    valuable would that be to you? *(Not / Slightly / Moderately / Very /
    Extremely valuable)*
17. Would you pay for it? *(No, only free / Maybe a small one-time fee / Maybe a
    subscription / Only if it also saved me money on bookings)*

### E. Open-ended (the gold)
18. What is the **single most frustrating** part of planning a trip for you?
19. The last time an app or AI let you down while planning, what happened?
20. *(Optional)* Email if willing to do a 30-min paid interview.

**Analysis targets:** % spending 6h+ (Q3), % using 4+ tools (Q4), mean pain
scores (Q7–13), % abandoning (Q13), trust distribution (Q14), willingness (Q16–17).
These become the quantified backbone of the problem statement.

---

## 6. Interview Discussion Guide (30 min, semi-structured)

**Goal:** understand the *story* and emotions behind the numbers. Ask about
real past behavior, not hypotheticals ("Tell me about the last time…").

**Warm-up (3 min)**
- Tell me about the last trip you planned. Where, who with, why?

**The planning story (12 min)** — walk through it chronologically
- Where did you start? What did you do next? *(let them narrate; don't lead)*
- Which tools did you open? Why switch between them?
- Where did you get stuck, frustrated, or spend more time than expected?
- How did you keep track of everything? Show me, if you still have it.
- How did you handle budget? Did you ever go over? How did you know?
- Did you use ChatGPT/Gemini? What was good? What made you distrust it?

**Emotions & workarounds (6 min)**
- What was the worst part? The best part?
- Did you ever almost give up? What made you push through — or not?
- If you could wave a wand and fix one thing about planning, what?

**Trust probe (5 min)**
- Imagine an AI hands you a complete, personalized itinerary. What's your gut
  reaction? What would you check before trusting it?
- What would make you *never* use it again on the first try?

**Wrap (2 min)**
- If this existed and was free, would you use it for your next trip? For what
  specifically? Anyone you'd recommend I talk to?

**Note-taking:** capture verbatim quotes, observed (not just reported)
behaviors, and every workaround/tool. Tag pains as
`frequency × severity` for later prioritization.

---

## 7. Synthesis Method

1. Transcribe interviews; extract every pain, quote, and workaround onto cards.
2. Affinity-map into themes; name each theme as a **Job To Be Done**
   ("When I ___, I want to ___, so I can ___").
3. Rank themes by (survey frequency) × (interview severity).
4. Map each surviving theme to: (a) is it already served well by an incumbent?
   (b) does one of our differentiators address it? → feeds `04_Gap_Analysis.md`.
5. Update / rewrite the Charter problem statement from evidence → `05_Problem_Statement.md`.

---

## 8. Status & Next Action

- [x] Instruments designed (this document)
- [ ] Survey deployed (owner: __, target date: __)
- [ ] ≥60 survey responses collected
- [ ] ≥8 interviews completed
- [ ] Synthesis complete → problem statement revised with primary data

Until primary data is collected, the problem statement in `05_` is built on
**secondary research + real public voice-of-customer** and is explicitly marked
as such. It should be revisited once fieldwork lands.
