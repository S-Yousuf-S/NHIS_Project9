# 📰 GISTWIRE — NEWS RESEARCH AUTOMATION TOOL
### *From a search phrase to a sourced, translated news briefing you can download*

![Python](https://img.shields.io/badge/Language-Python%203.13-blue)
![Domain](https://img.shields.io/badge/Domain-News%20Research%20%2F%20Generative%20AI-blueviolet)
![LLM](https://img.shields.io/badge/LLM-Groq%20%2B%20Gemini%20fallback-orangered)
![Data](https://img.shields.io/badge/Data-NewsAPI-1A73E8)
![Framework](https://img.shields.io/badge/Framework-LangChain-1c3c3c)
![App](https://img.shields.io/badge/App-Streamlit-ff4b4b)
![Tests](https://img.shields.io/badge/Test%20Cases-69-success)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

### **From Hundreds of Headlines to One Page You Can Trust**

Anyone researching a company, an industry or a topic has the same problem: dozens of articles, no time to read them all, and no easy way to see what they agree on. This project builds **Gistwire**, a Streamlit web app that takes a search phrase, fetches recent articles from **NewsAPI**, keeps only the ones that really match, and asks a large language model to write a short, sourced briefing in which every claim points back to a numbered article.

Rather than stopping at a summary, Gistwire lets the reader choose between four answer options, judge the tone of each article, see how much coverage a topic has had week by week, read the result in **Hindi, Marathi, Tamil, Spanish, French or Korean**, and download it as a **Word** or **PDF** report. If one model cannot answer, another takes over automatically and the page says which one wrote the answer.

---

<p align="center">
  <img src="./assets/hero_image.png" width="100%" alt="Gistwire — key project facts"/>
</p>
<p align="center"><i>The project in twelve facts — what it does, how far it can be trusted, and how it was tested.</i></p>

---

> **⚠️ EVALUATION NOTICE:**
> A supplementary slide deck ([`Gistwire_Presentation_YS.pptx`](./Gistwire_Presentation_YS.pptx)) covering the design,
> the results and the live app, and the full test report
> ([`Gistwire_Test_Cases.pdf`](./Gistwire_Test_Cases.pdf)) with 69 test cases, screenshots and the defects found and fixed,
> are included in this repository.

---

## 🔴 Live App

**[Gistwire — Get the gist of the news](https://thegistwire.streamlit.app/)**

Type a company, an industry or a topic (for example *Semiconductor industry*), choose a research mode, pick an answer option and press **Get News**. Narrow the results by date, source or sort order, read the summary, the articles, the tone of each article and the weekly coverage trend, then translate the results or download them.

> **Note:** the app wakes up when someone opens it after a quiet period, so the first visit can take a moment. News comes from the free NewsAPI plan: articles are about one day old and go back about four weeks.

---

## 📌 Project Overview

A student, analyst or investor wants to know what has been reported about a subject, what the main developments are, and what they might mean, without trusting a summary that cannot be checked. The question this project answers:

> **Can recent news be turned into a short briefing in which every statement can be traced to its source article, with the choice of model, language and format left to the reader?**

---

## 🎯 Project Objectives

- Retrieve recent articles for any query through the NewsAPI client, with date, source and sort filters.
- Clean the articles (HTML, duplicates, other-language titles) and keep only those whose title or description really mentions the search.
- Build prompts with LangChain that ground the summary in the retrieved articles, cite them by number and keep reported facts apart from possible implications.
- Offer four answer options, with an automatic fallback so a failing model never ends the session.
- Judge the tone of each article and show weekly coverage for the query.
- Translate the results into six languages and export them as Word and PDF reports.
- Let users save searches for the visit and download any of them.
- Test the tool on the sample queries, on invalid input and on failures, and record the evidence.

---

## 🚀 Project Pipeline at a Glance

| Component | Environment | Purpose | Key Output |
|---|---|---|---|
| **langchain_config.py** | Backend module | NewsAPI retrieval, cleaning and relevance filter, LangChain prompts, model fallback, sentiment, translation, Word and PDF builders | Summary, tones, translations, report files |
| **gistwire_app.py** | Local (VS Code) / Streamlit Cloud | The web interface: search, filters, tabs, translation, downloads, saved searches | Deployed Streamlit app |
| **assets/** | Runtime files | Logos, the README image and the fonts used in PDF reports | — |

There is **no notebook**. The project is two Python files and a Streamlit app.

---

## 🔄 How It Works

```text
Query ─► NewsAPI (4× the articles asked for) ─► Clean + relevance filter ─► Numbered article list
                                                                                  │
        Word / PDF report ◄─ Translation ◄─ Summary, tone, trend ◄─ LangChain prompt ─► Model chain
                                                                                  (chosen option first,
                                                                                   Backup if it fails)
```

1. **Retrieve.** NewsAPI matches the full text of articles, which the app never sees, so it asks for up to four times as many articles as needed and keeps those whose title or description mentions the searched words.
2. **Clean.** HTML is removed, duplicates are dropped, and titles in Chinese, Japanese or Korean script are filtered out on an English search.
3. **Summarise.** A LangChain chain (`PromptTemplate | model | StrOutputParser`) writes the briefing. Prompts treat article text as data, forbid invented facts and require `(Article N)` citations.
4. **Fall back.** The chosen option is tried first. On any failure (key, rate limit, timeout, empty answer) the next option answers and the page says which one did.
5. **Analyse.** One more call rates the tone of each article. A separate NewsAPI count gives the weekly coverage chart.
6. **Translate and export.** The summary, article texts and tone notes are translated in parallel, then the result is built as Word or PDF.

---

## 🧠 Answer Options

People see plain names. The model behind each one appears only in the hover text next to the **Model** setting.

| Option shown | Runs on | Best for |
|---|---|---|
| **Quick Response** | GPT-OSS 20B (Groq) | Quick answers on simple topics |
| **Balanced Response** *(default)* | GPT-OSS 120B (Groq) | Best balance of quality and speed |
| **Alternative Response** | Qwen 3.8 27B (Groq) | A second opinion from a different engine |
| **Backup Response** | Google Gemini | Takes over automatically if another option cannot answer |

All four receive the same articles and the same instructions. They report the same facts, but wording and layout can differ.

---

## 🖥️ The App — Gistwire

**Search and settings (sidebar)**
- **Model**, **Research mode** (Topic news or Company research), **Date range** (calendar plus 7d, 14d and 28d buttons), **Sort by** (newest, most relevant, most popular), **Articles to retrieve** (5 to 20), **Sources**.
- **Extras:** Sentiment analysis and Coverage trend can be switched off to save requests.
- **Saved searches:** keep a search for the visit, load it again, download it as a Word file with one icon, or remove it.

**Results (main page)**
- **Summary:** a briefing with a *Generated by* badge. Topic mode gives an executive summary, key developments, implications, and sources. Company mode gives an overview, developments, business and financial implications, risks, and sources.
- **Articles:** numbered cards with source, date and a link to the original.
- **Sentiment:** counts, a chart and a short reason for each article.
- **Coverage trend:** matching articles for each of the last four weeks.
- **Translate:** Hindi, Marathi, Tamil, Spanish, French or Korean. Only the results are translated. English is always the original.
- **Downloads:** Word for every language, PDF for English.

---

## 📂 Data Source

| Property | Detail |
|---|---|
| **Source** | NewsAPI `/v2/everything` through the `newsapi-python` client |
| **Plan** | Free (developer) plan |
| **Limits** | About 100 requests a day, articles delayed by 24 hours, searches reach back about one month |
| **Fields used** | Title, description, source, publication time, link |
| **Not available** | The full article text, so summaries rest on titles and descriptions |

> Each search uses one NewsAPI request for the articles, plus four more when Coverage trend is on (one for each week). With the trend on, the free plan therefore allows about 20 searches a day. The list of sources is fetched once and cached.

---

## 🗺️ Brief Tasks and Where They Are Answered

| Brief task | Where in the code | In the app |
|---|---|---|
| 1.1–1.3 Libraries, keys, environment | `requirements.txt`, `.env.example`, `missing_setup()` | Setup message if a key is missing |
| 2.1–2.2 LangChain and Groq | `langchain_config.py`, `get_llm()` | — |
| 3.1–3.3 and 4.2 Streamlit interface | `gistwire_app.py` | The whole app |
| 4.1 and 4.4 NewsAPI and workflow | `get_news_articles()`, `clean_articles()`, `is_relevant()`, `TOPIC_TEMPLATE`, `COMPANY_TEMPLATE` | Search box, Summary and Articles tabs |
| 5.1–5.3 Testing | `Gistwire_Test_Cases.pdf` | — |
| 6.1–6.3 README, requirements, structure | `README.md`, `requirements.txt` (the app file is named `gistwire_app.py`) | — |
| 6.4 Deployment | Streamlit Secrets, `.gitignore` | The live app |
| 7.1 Authentication | Not built; listed in Future Scope | — |
| 7.2 Filters, cards, loading indicators | Sidebar filters, article cards, spinners | Sidebar, Articles tab |
| 7.3 Saved queries, exports, sentiment, historical analysis, company research | `analyse_sentiment()`, `get_coverage_trend()`, `build_docx_report()`, `build_pdf_report()` | Sentiment, Coverage trend, downloads, saved searches |
| 7.4 Model selection | `MODEL_OPTIONS`, `run_chain()` | Model setting |
| Beyond the brief | `translate_result()`, `suggest_query()` | Translate menu, "Did you mean" button |

---

## 🧩 Function Documentation

### `get_news_articles(query, start=None, end=None, source_ids=(), sort_by="publishedAt", page_size=10, language="en")`

Returns cleaned, relevant articles for a query. It asks NewsAPI for up to `min(100, page_size × 4)` articles, removes HTML and duplicates, drops articles whose title and description do not mention the searched words, and trims the list to `page_size`.

| Parameter | Type | Description |
|---|---|---|
| `query` | `str` | Search text. Quoted names must appear exactly. Plain words must mostly appear. |
| `start`, `end` | `date` or `None` | Date range. The whole end day is included. |
| `source_ids` | `tuple` | NewsAPI source ids. Empty means every source. |
| `sort_by` | `str` | `publishedAt`, `relevancy` or `popularity`. |
| `page_size` | `int` | Number of articles to return. |

**Returns** a list of dictionaries with `title`, `description`, `source`, `published`, `url`.

### `generate_summary(query, articles, mode, model_label)`

Builds the Topic or Company prompt and runs it through the model chain. **Returns** `{"text", "model", "attempts"}`, where `model` is the option that answered and `attempts` lists why earlier options failed.

### `analyse_sentiment(query, articles, model_label)`

Rates each article as Positive, Neutral or Negative, with a one-line reason. **Returns** `{"items", "model"}`. `items` is `None` when the answer cannot be read, and the page then says the tone could not be rated.

### `run_chain(template, variables, model_label, quick=False)`

The shared model runner. It tries the chosen option first, then Backup Response (Gemini), then the other Groq options, skipping any option that has no key. It logs each failure to the terminal and raises `LLMUnavailableError` with a plain-language reason for each option when none can answer. `quick=True` asks the GPT-OSS models to think briefly and turns off automatic retries, which is used for translation.

### `translate_result(result, language, model_label)` and `localise(result, language)`

`translate_result` translates the summary and the article texts at the same time, checks that a non-English translation is not still mostly English and asks once more if it is. `localise` returns the result in the chosen language, or the English original.

### `build_docx_report(result)` and `build_pdf_report(result)`

Return the report as bytes. Word uses `python-docx` and PDF uses `fpdf2`. Both use the same parser for the summary, so they show the same content. Reports carry the logo, the search settings (mode, period, number of articles, time, which option wrote it, language), the summary, and the article list with each article's source, date, link and tone. Fonts for Hindi, Marathi, Tamil and Korean are set for Word. The PDF uses bundled DejaVu fonts and is offered for English only.

---

## 🗂️ Repository Structure

```text
NHIS_Project9/
│
├── assets/                              # Logos, fonts and the README hero image
│   ├── hero_image.png
│   ├── logo_icon.png
│   ├── logo_wordmark.png
│   ├── logo_wordmark_white.png
│   └── fonts/                           # DejaVuSans.ttf, DejaVuSans-Bold.ttf
│
├── .streamlit/config.toml               # App theme
│
├── gistwire_app.py                      # Streamlit app (interface)
├── langchain_config.py                  # Backend: news, prompts, models, translation, reports
├── Gistwire_Test_Cases.pdf              # Test report
├── Gistwire_Presentation_YS.pptx        # Slide deck
│
├── requirements.txt                     # Pinned dependencies
├── .env.example                         # Names of the settings, with no real keys
├── .gitignore
├── LICENSE
└── README.md
```

---

## 📦 Library Architecture

| Library | Purpose |
|---|---|
| **langchain-core** | Prompt templates, chains, output parsing |
| **langchain-groq** | Groq-hosted models |
| **langchain-google-genai** | Google Gemini (the backup) |
| **newsapi-python** | NewsAPI client |
| **python-docx** | Word reports |
| **fpdf2** | PDF reports |
| **pandas** | Tables and charts data |
| **python-dotenv** | Reads `.env` locally |
| **streamlit** | The app |

Exact pinned versions are in `requirements.txt`.

---

## 💻 Installation & Setup

### Step 1 — Get the three keys

| Setting | Where to get it | Used for |
|---|---|---|
| `NEWS_API_KEY` | newsapi.org (free account) | Articles |
| `GROQ_API_KEY` | console.groq.com | The three Groq options |
| `GOOGLE_API_KEY` | aistudio.google.com | Backup Response |

At least `NEWS_API_KEY` and one model key are needed. Options without a key are skipped.

### Step 2 — Run the app locally

```bash
git clone https://github.com/S-Yousuf-S/NHIS_Project9.git
cd NHIS_Project9
python -m venv .venv
```

**Windows:** `.venv\Scripts\activate`
**macOS / Linux:** `source .venv/bin/activate`

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and put your keys in it:

```text
NEWS_API_KEY=your-newsapi-key
GROQ_API_KEY=your-groq-api-key
GOOGLE_API_KEY=your-google-api-key
```

```bash
streamlit run gistwire_app.py
```

> `.env` is listed in `.gitignore` and must never be uploaded. The code contains no keys.

### Step 3 — Deploy on Streamlit Community Cloud

1. Push the repository to GitHub, without `.env`.
2. On share.streamlit.io choose **Create app**, select the repository, the branch and `gistwire_app.py` as the main file.
3. In **Advanced settings** choose Python 3.13 and paste the three keys into **Secrets**:

```toml
NEWS_API_KEY = "your-newsapi-key"
GROQ_API_KEY = "your-groq-api-key"
GOOGLE_API_KEY = "your-google-api-key"
```

Secrets become environment variables, so the same code runs locally and in the cloud.

---

## ✅ Testing

The full report is [`Gistwire_Test_Cases.pdf`](./Gistwire_Test_Cases.pdf). Each test has steps, an expected result, the actual result and a screenshot.

| Group | Tests | What it checks |
|---|---|---|
| Basic functionality | 3 | Local start, live link, a valid query end to end |
| Sample queries | 8 | The seven brief queries, including an empty and an unrelated one, and a misspelt company name |
| Summary validation | 6 | Citations, source links and dates, facts kept apart from implications, relevance |
| Failure handling | 6 | Missing key, wrong key, model unavailable, all models down, rate limit, no network |
| Model selection | 6 | The four options, the hover text, the same facts across options |
| Filters and research modes | 7 | Dates, quick ranges, sorting, article count, sources, Company mode |
| Sentiment and coverage trend | 3 | Tone, weekly chart, extras switched off |
| Translation | 13 | Six languages, completeness, fallback, speed, tone labels, the Translate menu |
| Downloads | 5 | Word and PDF in English, Word in Hindi, PDF off for other languages |
| Saved searches | 4 | Save, load, download, remove |
| Interface | 4 | Help icons, tooltip layout, branding |
| Setup and security | 4 | Clean install, no keys in the repository, no keys in errors, the deployed app |

**Defects found while testing and fixed (20).** The ones that changed the design most:

- **Unrelated articles.** NewsAPI matches the whole article text, so a search such as *Golden Globes* returned unrelated stories. A relevance check and a fourfold fetch fixed it.
- **Retired models.** The first Groq models were no longer available for the account, so every option failed. The options now use models that were tested with a direct call.
- **Incomplete translation.** Early translations left English sentences behind. A stricter prompt, a completeness check and one automatic retry fixed it.
- **Slow translation.** Three long calls in a row took about a minute, and a rate-limited call could wait over a minute on its own (Korean took 76.43 s). Translating the summary and articles at the same time, with brief reasoning and no automatic retries, brought Korean to 7.97 s. A real failure is now handled by the model chain, not by waiting.
- **Hidden network-error reason.** The status box collapsed and hid its own message. It now stays open and shows the reason.
- **English heading on a translated page.** "Executive summary" was sometimes left in English. The headings now come from a fixed list for all six languages.
- **No help for misspelt names.** NewsAPI does not correct spelling, so a "Did you mean" button was added. It never searches by itself.
- **PDF after switching languages.** The PDF is now built before its button is shown.

---

## 🛡️ Validation & Honest Limits

- **Titles and descriptions only.** NewsAPI does not give full article text, so a summary can miss details. Check important claims against the original articles.
- **Same facts, different words.** The four options report the same facts but write them differently.
- **Translations are machine translations.** Names and links may stay in English. The page says so, and English is always available.
- **PDF is English only.** The bundled PDF font does not cover Hindi, Marathi, Tamil or Korean, and adding them needs extra fonts and text shaping. Word works for every language.
- **Free plan limits.** About 100 NewsAPI requests a day (about 20 searches a day with Coverage trend on, because it makes four extra requests), a 24-hour delay and about one month of history. The free plan is meant for development, so a public or commercial service would need a paid plan.
- **Model limits.** The Alternative option allows only a small number of output tokens a minute on the free Groq plan, so long outputs such as translations can be answered by another option. The page names the option that answered.
- **Tone is a rough guide.** It is judged from the title and description only.

---

## 🙋 Frequently Asked Questions

### About the app

**Q: What is Gistwire, in one sentence?**

**A:** Gistwire is a website where you type a company, industry or topic and get a short briefing of the latest news about it, with every statement pointing to a numbered article.

**Q: Who is it for?**

**A:** Students, analysts and anyone who needs a quick, checkable overview of recent news without reading every article.

**Q: How do I use it?**

**A:** Type a topic in the search box, or click one of the example chips. Choose Topic news or Company research, pick an answer option, set the date range if you wish, and press **Get News**. Read the tabs. Use **Translate** for another language and the download buttons to keep the result.

**Q: What is the difference between Topic news and Company research?**

**A:** Topic news gives an executive summary, key developments, possible implications and sources. Company research gives a company overview, key developments, business and financial implications, risks and sources, and warns if the articles seem to be about different companies with the same name.

**Q: Why are there four answer options, and which should I choose?**

**A:** Each is a different AI model. **Balanced Response** is the default and a good choice for most searches. **Quick Response** is faster for simple topics. **Alternative Response** gives a second opinion from a different engine. **Backup Response** takes over if another option cannot answer. The real model name is shown when you hover over the **i** next to Model.

**Q: I searched the same topic with two options and got different summaries. Is something wrong?**

**A:** No. They use the same articles and report the same facts. The wording and layout can differ, as with two people writing from the same notes. Compare the facts and the article numbers, not the sentences.

**Q: What does "Generated by" mean, and why did a different option answer?**

**A:** It names the option that wrote the summary. If your chosen option failed (for example because of a rate limit), the next one answers automatically, and a note explains why.

**Q: Why do I get fewer articles than I asked for?**

**A:** The app keeps only articles whose title or description really mentions your search. If few articles pass, fewer are shown. Try broader words, a longer date range or fewer source filters.

**Q: Why are the newest articles not there?**

**A:** The free NewsAPI plan delays articles by 24 hours and goes back about one month.

**Q: What do the tone labels mean?**

**A:** Each article is rated Positive, Neutral or Negative, with a short reason. It is judged from the title and description only, so treat it as a rough guide.

**Q: What does the Coverage trend show?**

**A:** The number of matching articles NewsAPI reports for each of the last four weeks. It depends on your wording and your source filters.

**Q: How accurate is the translation?**

**A:** It is a machine translation. Names, numbers and links may stay in English. Check important details against the English original, which you can return to at any time.

**Q: Why can I download a PDF in English but only Word in other languages?**

**A:** The PDF font used by the app does not cover Indic and Korean scripts, and adding them needs extra fonts and text shaping, which was left for a later version. Word handles all six languages, so Word works for every language.

**Q: What does "Save this search" do?**

**A:** It keeps the search in the sidebar for this visit. You can load it again, download it as a Word file with the download icon, or remove it. Refreshing the page clears the list. The app has no accounts and stores nothing about you.

**Q: Does the app keep my searches or personal details?**

**A:** Gistwire itself keeps nothing: there are no accounts and no database, and saved searches disappear when the page is refreshed. Your search text is sent to NewsAPI and to the chosen model provider to produce the result, and each provider handles it under its own terms.

**Q: Can I rely on it to make decisions?**

**A:** No. It is a learning project. Summaries are written from titles and descriptions and can miss details. Use it to explore a subject and check the original articles before deciding anything important.

**Q: Is it free to use?**

**A:** Yes. The live app is free to open. It runs on free plans, so it can be slow or limited if many people use it at once.

**Q: The page says no relevant articles were found. What should I do?**

**A:** Check the spelling (a "Did you mean" button appears for likely typos), use broader words, widen the date range, or remove source filters. Quoted names must appear exactly in an article's title or description.

**Q: Can I search news in other languages?**

**A:** Searches run on English news. You can read the result in six other languages with the Translate menu.

### Under the hood

**Q: How does it stop the model from inventing facts?**

**A:** The prompt gives the model only the fetched articles, tells it to treat them as data and not as instructions, forbids invented facts, statistics or sources, requires `(Article N)` citations, and asks it to say when information is insufficient. This lowers the risk but does not remove it, so the original links are always shown.

**Q: What triggers the fallback, and how is the order chosen?**

**A:** Any failure: a missing or rejected key, a rate limit, a timeout, or an empty answer. The order is your choice, then Backup Response (a different provider), then the other Groq options. Options without a key are skipped.

**Q: What does the relevance filter do, and when does it not apply?**

**A:** After asking NewsAPI for four times the articles needed, it keeps those whose title or description mentions the search: a quoted name must appear exactly, and at least half of plain words must appear. Searches that use AND, OR, NOT or brackets are left to NewsAPI.

**Q: How many NewsAPI requests does one search use?**

**A:** One, plus four more when Coverage trend is on. On the free plan (about 100 requests a day) that is about 20 searches a day with the trend on.

**Q: Why only titles and descriptions?**

**A:** The free NewsAPI plan does not return the full article text. The summary can therefore miss details, and the tone rating is only a rough guide.

**Q: How was the fallback tested?**

**A:** With simulated failures: missing key, wrong key, unavailable model, all models down, rate limit and no network (test group D). It was not forced against real rate limits, so real-world behaviour may differ slightly.

### Running it yourself

**Q: Which keys do I need?**

**A:** A NewsAPI key and at least one model key (Groq or Google). Options with no key are skipped.

**Q: Where do I put my keys?**

**A:** In a `.env` file when running locally, and in **Secrets** on Streamlit Cloud. Never put them in the code or upload `.env`.

**Q: Why does the page say a setting is missing?**

**A:** One of the keys is not set. The message names it.

**Q: A model option shows an error. What now?**

**A:** Nothing: the next option answers by itself. The terminal shows the full reason for each failure.


---

## 📌 Conclusion

Gistwire takes a search phrase to a sourced briefing in seconds. It keeps only relevant articles, ties every claim to a numbered article, lets the reader choose the model, language and format, and carries on when a model or service fails. It was tested with 69 test cases, and the problems found along the way are recorded with their fixes.

**Final verdict:** a dependable research assistant for a first overview of recent news, with limits the project states openly: titles and descriptions only, a free news plan, and machine translation.

---

## 🚀 Future Scope

- Send topic alerts and a daily email briefing.
- Add sign-in so saved searches last between visits.
- Use a paid news plan for a public service, with full-text retrieval and a longer history where licences allow.
- Add more languages, and PDF reports for Indic and Korean scripts, which need extra fonts and text shaping.
- Add voice search.
- Move to production hosting with its own web address. Vercel was explored, but it would need the interface rebuilt as a web front end that calls the Python code.

---

## 📚 References (for ideas only)

- [python-dotenv · PyPI](https://pypi.org/project/python-dotenv/)
- [Get started · News API](https://newsapi.org/docs/get-started)
- [Overview · GroqDocs](https://console.groq.com/docs/overview)

---

## 📜 License & Acknowledgements

This project's own code is released under the **MIT License** (see [`LICENSE`](./LICENSE)).

| Component | Used for | Terms |
|---|---|---|
| **NewsAPI** | Articles | NewsAPI terms. The free plan is for development use. |
| **Groq and Google Gemini** | Summaries, tone, translation | Each provider's terms |
| **Open-source libraries** (LangChain, Streamlit, python-docx, fpdf2, pandas) | The app | Each library's own licence |
| **DejaVu Sans** fonts | PDF reports | Free font licence |

Articles belong to their publishers and are shown only as titles, descriptions and links. Gistwire is a learning project, and its summaries are not advice.

---

# 👤 Author

**Yousuf S. R. Sakkaf**

**GitHub:** [https://github.com/S-Yousuf-S](https://github.com/S-Yousuf-S?tab=repositories)

---

⭐ *If you found this project helpful or insightful, consider giving the repository a star.*
