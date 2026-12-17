"""
================================================================================
 GISTWIRE_APP.PY

 Project      : NHIS Project 9 - Gistwire (News Research Tool)
 Author       : Yousuf S. R. Sakkaf
 Description  : Streamlit interface of Gistwire. An analyst types a company,
                industry or any news topic, picks a model and optional filters,
                and gets a grounded summary of recent news with the source
                articles, a sentiment view, a coverage trend and Markdown / CSV
                export. Searches can be saved and run again. The retrieval,
                prompts and model handling are in langchain_config.py.
 Scope        : Any news topic or company, English first. Needs NEWS_API_KEY and
                GROQ_API_KEY (GOOGLE_API_KEY optional, used as the backup model).
 Contents     : 1. Settings, colours and styling
                2. Cached lookups
                3. State and callbacks
                4. Sidebar (about, model, filters, saved searches)
                5. Search
                6. Results
                7. Page
 Run          : streamlit run gistwire_app.py
================================================================================
"""

import base64
import html
import re
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

from langchain_config import (COMPANY_MODE, LANGUAGES, MODEL_OPTIONS, NEWS_WINDOW_DAYS, ORIGINAL_LANGUAGE,SENTIMENT_LABELS, SENTIMENT_WORDS, SORT_OPTIONS, TOPIC_MODE,
                              LLMUnavailableError, analyse_sentiment, available_model_labels, build_docx_report, build_pdf_report,build_query, default_model_label, 
                              describe_error, format_published, generate_summary, get_coverage_trend, get_news_articles, get_source_options, localise, missing_setup, now_text, suggest_query, translate_result)

# ------------------------------------------------------------------------------
# Settings
# ------------------------------------------------------------------------------
NAVY, PAGE = "#0F2A5C", "#EEF3FB"                                       # deep blue (sidebar, hero) and the tinted page background
BLUE, BLUE_DEEP, BLUE_TINT = "#1A73E8", "#1557B0", "#E8F0FE"          # NewsAPI blue
CORAL, CORAL_TINT, CORAL_TEXT = "#F76B52", "#FEECE7", "#9A3412"       # softened Groq orange-red (kept apart from the error red)
INK, MUTED, BORDER = "#0C0A09", "#766F6B", "#E7E5E4"                  # Groq docs greys
TONE_STYLE = {"Positive": ("#166534", "#DCFCE7"), "Neutral": ("#44403C", "#F4F4F4"), "Negative": ("#991B1B", "#FEE2E2")}

EXAMPLES = {"AI investments": "Artificial intelligence investments", "Electric vehicles": "Electric vehicle market",
            "Semiconductors": "Semiconductor industry", "Reliance Industries": "Reliance Industries"}      # button label -> query
MAX_SAVED = 30
TODAY = date.today()
EARLIEST = TODAY - timedelta(days=NEWS_WINDOW_DAYS)
ASSETS = Path(__file__).parent / "assets"


DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

def file_slug(text):
    """A safe, short piece of a file name made from the query."""
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:40] or "search"

def logo_uri(name):
    """Return an image of the assets folder as a data URI (empty text when the file is missing)."""
    try:
        return "data:image/png;base64," + base64.b64encode((ASSETS / name).read_bytes()).decode()
    except OSError:
        return ""


ICON_FILE = ASSETS / "logo_icon.png"
st.set_page_config(page_title="Gistwire", page_icon=str(ICON_FILE) if ICON_FILE.exists() else "📰", layout="wide")

CSS = f"""
<style>
.block-container {{ padding-top: 2rem; max-width: 1180px; }}
footer {{ visibility: hidden; }}
.hero {{ position: relative; overflow: hidden; border-radius: 18px; padding: 34px 38px 70px;background: radial-gradient(circle at 90% 8%, rgba(247,107,82,.85) 0%, rgba(247,107,82,.25) 24%, rgba(247,107,82,0) 46%),linear-gradient(120deg, {NAVY} 0%, {BLUE_DEEP} 58%, {BLUE} 100%); }}
.hero .kicker {{ display: inline-block; font-size: .74rem; font-weight: 800; letter-spacing: .14em; color: #FFD7CF; text-transform: uppercase; }}
.hero h1, .hero h1 span {{ color: #fff; }}
.hero h1 {{ margin: 6px 0 0 0; padding: 0; font-size: 2.35rem; font-weight: 800; line-height: 1.15; color: #fff; letter-spacing: -.01em; }}
.hero h1 span.hl {{ color: #FF9C8A; }}
.hero p {{ margin: 8px 0 0 0; max-width: 640px; color: #DCE8FB; font-size: 1.02rem; }}
.hero .rule {{ width: 64px; height: 4px; border-radius: 4px; background: {CORAL}; margin-top: 14px; }}
[data-testid="stForm"] {{ position: relative; z-index: 2; background: #fff; border-radius: 14px; padding: 16px 20px 6px; width: calc(100% - 56px); margin: -46px auto 4px;box-shadow: 0 14px 34px rgba(15,42,92,.20); }}
[data-testid="stForm"] button {{ background: {CORAL}; border-color: {CORAL}; color: {NAVY}; font-weight: 800; }}
[data-testid="stForm"] button:hover {{ background: #FF8570; border-color: #FF8570; color: {NAVY}; }}
.side-logo img {{ width: 78%; max-width: 210px; display: block; margin: 2px 0 8px; }}
.side-tag {{ color: #FF9C8A; font-weight: 700; font-size: .86rem; letter-spacing: .02em; margin: 0 0 6px; }}
.side-about {{ color: #C9D6EE; font-size: .86rem; line-height: 1.5; margin: 0 0 4px; }}
.side-rule {{ height: 1px; background: rgba(255,255,255,.14); margin: 12px 0 8px; }}
.badge {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: .8rem; font-weight: 700; }}
.badge.model {{ background: {CORAL_TINT}; color: {CORAL_TEXT}; }}
.badge.mode {{ background: {BLUE_TINT}; color: {BLUE_DEEP}; }}
.st-key-summary_box {{ background: #fff; border: 1px solid {BORDER}; border-top: 4px solid {CORAL}; border-radius: 12px; padding: 14px 20px 8px; }}
.st-key-summary_box h1, .st-key-summary_box h2, .st-key-summary_box h3 {{ font-size: 1.12rem; font-weight: 700; color: {BLUE_DEEP}; margin: 1rem 0 .2rem; padding: 0; }}
.card {{ background: #fff; border: 1px solid {BORDER}; border-left: 5px solid {BLUE}; border-radius: 12px; padding: 12px 16px; margin-bottom: 10px; }}
.card:hover {{ box-shadow: 0 6px 18px rgba(26,115,232,.12); }}
.card .top {{ display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; }}
.card .title {{ font-weight: 700; font-size: 1.04rem; line-height: 1.35; }}
.card .title a {{ color: {BLUE_DEEP}; text-decoration: none; }}
.card .title a:hover {{ text-decoration: underline; }}
.card .meta {{ margin-top: 4px; font-size: .82rem; color: {MUTED}; }}
.card .desc {{ margin-top: 8px; font-size: .93rem; color: {INK}; }}
.card .why {{ margin-top: 6px; font-size: .84rem; color: {MUTED}; font-style: italic; }}
.card .num {{ font-size: .75rem; font-weight: 700; color: {MUTED}; white-space: nowrap; }}
[data-testid="stTooltipIcon"] button[aria-label^="Help for"] {{ position: relative; }}
[data-testid="stTooltipIcon"] button[aria-label^="Help for"] svg {{ opacity: 0; }}
[data-testid="stTooltipIcon"] button[aria-label^="Help for"]::before {{ content: "i"; position: absolute; inset: 0; margin: auto; display: flex; align-items: center; justify-content: center;width: 15px; height: 15px; border: 1.5px solid currentColor; border-radius: 50%; opacity: .8; pointer-events: none;font: italic 700 10px/1 Georgia, "Times New Roman", serif; }}
[data-testid="stTooltipContent"] {{ max-width: 280px; white-space: normal; text-align: left; line-height: 1.45; }}
.foot {{ text-align: center; color: {MUTED}; font-size: .85rem; margin-top: 28px; }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

problems = missing_setup()
if problems:
    st.markdown('<div class="hero" style="padding-bottom:34px;"><h1>Gist<span class="hl">wire</span></h1></div>', unsafe_allow_html=True)
    st.error(f"Missing setting: {', '.join(problems)}. Add it to the .env file (running locally) or to the app's Secrets "
             "(Streamlit Community Cloud), then restart the app. See .env.example for the names.")
    st.stop()

# ------------------------------------------------------------------------------
# Cached lookups (they save NewsAPI requests: the free plan allows only a limited number per day)
# ------------------------------------------------------------------------------
@st.cache_data(ttl=900, show_spinner=False)
def cached_articles(query, start, end, source_ids, sort_by, count):
    return get_news_articles(query, start=start, end=end, source_ids=source_ids, sort_by=sort_by, page_size=count)


@st.cache_data(ttl=3600, show_spinner=False)
def cached_trend(query, source_ids):
    return get_coverage_trend(query, source_ids=source_ids)


@st.cache_data(ttl=86400, show_spinner=False)
def cached_sources():
    return get_source_options()


# ------------------------------------------------------------------------------
# State and callbacks
# ------------------------------------------------------------------------------
LABELS = available_model_labels()
DEFAULTS = {"query_text": "", "model_label": default_model_label(), "mode": TOPIC_MODE, "n_articles": 10, "sort_label": "Newest first",
            "date_range": (TODAY - timedelta(days=7), TODAY), "source_ids": [], "want_sentiment": True, "want_trend": False, "saved_queries": [],
            "language_choice": next(iter(LANGUAGES)), "view_language": ORIGINAL_LANGUAGE}
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)


def set_range(days):
    st.session_state["date_range"] = (TODAY - timedelta(days=days), TODAY)
    
def use_example(text):
    st.session_state.update(query_text=text, run_requested=True)

def _identity(item):
    return {key: value for key, value in item.items() if key not in ("saved_at", "snapshot")}


def save_current_search():
    result = st.session_state.get("result")
    if result:
        entry = {**result["settings"], "query": result["query_text"], "saved_at": now_text(),
                 "snapshot": {key: value for key, value in result.items() if key != "translations"}}      # kept so it can be downloaded later
        saved = [item for item in st.session_state["saved_queries"] if _identity(item) != _identity(entry)]
        st.session_state["saved_queries"] = ([entry] + saved)[:MAX_SAVED]


def load_saved(index):
    item = st.session_state["saved_queries"][index]
    start, end = (max(date.fromisoformat(item[name]), EARLIEST) for name in ("start", "end"))
    st.session_state.update(query_text=item["query"], mode=item["mode"], n_articles=item["count"], sort_label=item["sort_label"],
                            date_range=(min(start, end), min(end, TODAY)), source_ids=list(item["source_ids"]),
                            want_sentiment=item["want_sentiment"], want_trend=item["want_trend"], run_requested=True)
    if item["model_label"] in LABELS:
        st.session_state["model_label"] = item["model_label"]


def delete_saved(index):
    del st.session_state["saved_queries"][index]


def choose_language():
    """Show the results in the chosen language, translating them first if that has not been done yet."""
    state = st.session_state
    language, result = LANGUAGES[state["language_choice"]], state.get("result")
    if not result or language == ORIGINAL_LANGUAGE or language in result["translations"]:
        state["view_language"] = language
        return
    try:
        with st.spinner(f"Translating into {language}… this can take up to a minute. Please wait before choosing another language."):
            result["translations"][language] = translate_result(result, language, state["model_label"])
        state["view_language"] = language
    except LLMUnavailableError as exc:
        state["translate_error"] = "The translation could not be made: " + "; ".join(f"{label}: {reason}" for label, reason in exc.attempts) + "."


# ------------------------------------------------------------------------------
# Sidebar: model, filters, saved searches
# ------------------------------------------------------------------------------
try:
    source_options = cached_sources()
except Exception:                                                      # the source list is a convenience, never a blocker
    source_options = []
source_names = {item["id"]: item["name"] for item in source_options}
st.session_state["source_ids"] = [name for name in st.session_state["source_ids"] if name in source_names]
if st.session_state["model_label"] not in LABELS:
    st.session_state["model_label"] = default_model_label()

with st.sidebar:
    st.markdown(f'<div class="side-logo"><img src="{logo_uri("logo_wordmark_white.png")}" alt="Gistwire"></div>'
                '<p class="side-tag">Get the gist of the news.</p>'
                '<p class="side-about">Gistwire fetches recent articles on any company, industry or topic and has an AI model write a short, '
                'sourced briefing. Pick a model, narrow the filters and read the gist in seconds.</p><div class="side-rule"></div>',
                unsafe_allow_html=True)
    st.markdown("### Settings")
    model_label = st.selectbox("Model", LABELS, key="model_label",
                                help=MODEL_OPTIONS[st.session_state["model_label"]]["detail"] + " If this option cannot answer, another one takes over automatically.")
    st.caption(MODEL_OPTIONS[model_label]["note"])
    mode = st.radio("Research mode", [TOPIC_MODE, COMPANY_MODE], key="mode",
                    help="Topic news: any subject. Company research: searches the exact company name and writes a company briefing.")
    st.markdown("**Filters**")
    date_range = st.date_input("Date range", key="date_range", min_value=EARLIEST, max_value=TODAY,
                               help=f"The free NewsAPI plan reaches back about {NEWS_WINDOW_DAYS // 7} weeks, and articles arrive with a 24-hour delay.")
    
    quick = st.columns(3)
    for column, days in zip(quick, (7, 14, NEWS_WINDOW_DAYS)):
        column.button(f"{days}d", key=f"range_{days}", on_click=set_range, args=(days,), width="stretch", help=f"Search the last {days} days")
    st.selectbox("Sort by", list(SORT_OPTIONS), key="sort_label")
    
    st.slider("Articles to retrieve", 5, 20, key="n_articles")
    if source_options:
        st.multiselect("Sources", list(source_names), key="source_ids", format_func=source_names.get, max_selections=20,
                       placeholder="All sources", help="Pick one or more sources to narrow the search. Remove them all to search every source.")
    st.markdown("**Extras**")
    st.checkbox("Sentiment analysis", key="want_sentiment", help="Rates the tone of each article. Indicative only: it reads titles and descriptions.")
    st.checkbox("Coverage trend", key="want_trend", help="Counts matching articles for each of the last four weeks. Uses 4 extra NewsAPI requests.")

    saved = st.session_state["saved_queries"]
    with st.expander(f"Saved searches ({len(saved)})"):
        if not saved:
            st.caption("Save a search from the Summary tab to run it again later.")
        for index, item in enumerate(saved):
            load_col, download_col, delete_col = st.columns([5, 1.3, 1.3])
            load_col.button(item["query"][:30], key=f"load_{index}", on_click=load_saved, args=(index,), width="stretch",
                            help=f"{item['mode']} · {item['start']} to {item['end']} · saved {item['saved_at']}")
            download_col.download_button("", lambda item=item: build_docx_report(item["snapshot"]), file_name=f"gistwire_{file_slug(item['query'])}.docx",
                                         mime=DOCX_MIME, key=f"download_{index}", icon=":material/download:", help="Download this search as a Word document")
            delete_col.button("", key=f"delete_{index}", on_click=delete_saved, args=(index,), icon=":material/close:", help="Remove")
    st.caption("Saved searches last for this visit. Use the download icon to keep a copy.")

    with st.expander("How to use"):
        st.markdown("1. Type a company, industry or topic (or tap an example).\n"
                    "2. Choose **Topic news** or **Company research**, then set the dates and model.\n"
                    "3. Press **Get News**. Read the summary, check the articles, then download or save the search.")
    
    with st.expander("Good to know"):
        st.markdown("- Summaries use only the **titles and descriptions** NewsAPI returns, not the full articles.\n"
                    "- The free NewsAPI plan allows **100 requests a day**; articles are delayed by 24 hours.\n"
                    "- Searches are cached for 15 minutes to save requests.\n"
                    "- Verify important claims against the original articles.")
        st.markdown('<div class="side-rule"></div><p class="side-about"><b>GISTWIRE</b><i>(NHIS Project 9)</i><br>Built by Yousuf S. R. Sakkaf<br>'
                'NewsAPI · LangChain · Streamlit</p>', unsafe_allow_html=True)
    
# ------------------------------------------------------------------------------
# Search
# ------------------------------------------------------------------------------
def run_search():
    """Fetch the articles, then summarise, rate and trend them; keep the outcome in session state."""
    state = st.session_state
    query_text = state["query_text"].strip()
    if not query_text:
        st.warning("Please enter a research query.")
        return
    if not (isinstance(state["date_range"], tuple) and len(state["date_range"]) == 2):
        st.warning("Please pick both a start and an end date.")
        return
    start, end = state["date_range"]
    state.pop("result", None)
    state.update(view_language=ORIGINAL_LANGUAGE, language_choice=next(iter(LANGUAGES)))
    query = build_query(query_text, state["mode"])
    source_ids = tuple(state["source_ids"])
    notes = []
    with st.status("Researching…", expanded=True) as status:
        st.write("Retrieving news articles…")
        try:
            articles = cached_articles(query, str(start), str(end), source_ids, SORT_OPTIONS[state["sort_label"]], state["n_articles"])
        except Exception as exc:
            status.update(label="Could not retrieve news", state="error", expanded=True)
            reason = describe_error(exc)
            st.error(reason[:1].upper() + reason[1:])
            return
        result = {"query_text": query_text, "query": query, "articles": articles, "summary": None, "model": None, "sentiment": None,
                  "trend": None, "notes": notes, "generated_at": now_text(), "translations": {},
                  "settings": {"mode": state["mode"], "count": state["n_articles"], "sort_label": state["sort_label"], "start": str(start),
                               "end": str(end), "source_ids": list(source_ids), "model_label": state["model_label"],
                               "want_sentiment": state["want_sentiment"], "want_trend": state["want_trend"]}}
        if articles:
            st.write("Generating the news summary…")
            try:
                answer = generate_summary(query_text, articles, state["mode"], state["model_label"])
                result.update(summary=answer["text"], model=answer["model"])
                if answer["attempts"]:
                    notes.append("The selected model could not answer (" + "; ".join(f"{label}: {reason}" for label, reason in answer["attempts"])
                                 + f"), so the summary was written by {answer['model']}.")
            except LLMUnavailableError as exc:
                notes.append("The summary could not be generated: " + "; ".join(f"{label}: {reason}" for label, reason in exc.attempts)
                             + ". The retrieved articles are still shown.")
            if state["want_sentiment"] and result["summary"]:
                st.write("Rating article sentiment…")
                try:
                    rated = analyse_sentiment(query_text, articles, state["model_label"])
                    result["sentiment"] = rated["items"]
                    if rated["items"] is None:
                        notes.append("Sentiment could not be read from the model's answer, so it is not shown.")
                except LLMUnavailableError as exc:
                    notes.append("Sentiment analysis was skipped: " + "; ".join(f"{label}: {reason}" for label, reason in exc.attempts) + ".")
            if state["want_trend"]:
                st.write("Counting coverage by week…")
                try:
                    result["trend"] = cached_trend(query, source_ids)
                except Exception as exc:
                    notes.append("Coverage trend unavailable: " + describe_error(exc))
        state["result"] = result
        status.update(label="Done" if articles else "No articles found", state="complete", expanded=False)


# ------------------------------------------------------------------------------
# Results
# ------------------------------------------------------------------------------
def flat(markup):
    """Remove line indentation so Markdown never mistakes indented HTML for a code block."""
    return " ".join(line.strip() for line in markup.splitlines() if line.strip())


def article_card(number, article, tone):
    url = article["url"] if article["url"].startswith(("http://", "https://")) else "#"
    badge = ""
    if tone:
        colour, background = TONE_STYLE[tone["sentiment"]]
        badge = f'<span class="badge" style="color:{colour};background:{background};">{html.escape(tone.get("shown", tone["sentiment"]))}</span>'
    why = f'<div class="why">{html.escape(tone["reason"])}</div>' if tone and tone["reason"] else ""
    return flat(f"""
    <div class="card"><div class="top">
      <div><div class="title"><a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(article['title'])}</a></div>
      <div class="meta">{html.escape(article['source'])} · {html.escape(format_published(article['published']))}</div></div>
      <div style="text-align:right;"><div class="num">Article {number}</div>{badge}</div></div>
    <div class="desc">{html.escape(article['description'])}</div>{why}</div>""")


def render_result(result):
    shown = localise(result, st.session_state.get("view_language", ORIGINAL_LANGUAGE))      # the result in the chosen language
    articles, tones = shown["articles"], shown["sentiment"]
    settings = result["settings"]
    title_col, translate_col = st.columns([4, 1.4], vertical_alignment="center")
    title_col.markdown(f"#### Results for “{html.escape(result['query_text'])}”")
    if articles:
        with translate_col.popover("Translate", icon=":material/translate:", width="stretch"):
            with st.form("translate_form", border=False):      # a form keeps the popover open until Translate is pressed
                st.selectbox("Show the results in", list(LANGUAGES), key="language_choice",
                             help="Translates the summary, the articles and the tone notes. English is the original.")
                st.form_submit_button("Translate", on_click=choose_language, type="primary", width="stretch")
    st.markdown(f'<span class="badge mode">{settings["mode"]}</span> &nbsp;<span style="color:{INK};font-size:.88rem;">'
                f'{settings["start"]} to {settings["end"]} · {len(articles)} article(s) · sorted: {settings["sort_label"].lower()}</span>',
                unsafe_allow_html=True)
    if not articles:
        st.warning("No relevant news articles found. Check the spelling, or try broader words, a longer date range or fewer source filters.")
        if "suggestion" not in result:                                  # ask once per search; the news search does not correct spelling itself
            with st.spinner("Checking the spelling…"):
                result["suggestion"] = suggest_query(result["query_text"], st.session_state["model_label"])
        if result["suggestion"]:
            st.button(f"Did you mean “{result['suggestion']}”? Search for it", on_click=use_example, args=(result["suggestion"],))
        return
    if st.session_state.get("translate_error"):
        st.warning(st.session_state.pop("translate_error"))
    if shown["language"] != ORIGINAL_LANGUAGE:
        st.info(f"Showing the results in {shown['language']}. This is a machine translation; check important details against the English original "
                "(choose English in Translate to go back).")
    for note in result["notes"]:
        st.warning(note)

    names = ["Summary", "Articles"] + (["Sentiment"] if tones else []) + (["Coverage trend"] if result["trend"] else [])
    tabs = dict(zip(names, st.tabs(names)))

    with tabs["Summary"]:
        if shown["summary"]:
            with st.container(key="summary_box"):
                st.markdown(f'<span class="badge model">Generated by: {html.escape(result["model"])}</span>', unsafe_allow_html=True)
                st.markdown(shown["summary"])
            st.caption("Based only on the article titles and descriptions above. Verify important claims against the original articles."
                       + (" This is not investment advice." if settings["mode"] == COMPANY_MODE else ""))
        else:
            st.info("No summary is available for this search. The retrieved articles are in the Articles tab.")
        slug, english = file_slug(result["query_text"]), shown["language"] == ORIGINAL_LANGUAGE
        
        left, middle, right = st.columns(3)
        left.download_button("Download Word (.docx)", lambda: build_docx_report(shown), f"gistwire_{slug}_{shown['language'].lower()}.docx", DOCX_MIME,
                             key=f"download_docx_{shown['language']}", width="stretch")
        save_column = right
        if english:                                                     # the PDF is English only, so other languages show no PDF button
            try:
                pdf_bytes = build_pdf_report(shown)
                middle.download_button("Download PDF", pdf_bytes, f"gistwire_{slug}.pdf", "application/pdf", key="download_pdf", width="stretch")
            except Exception as exc:                                    # show the reason instead of a silent "failed to download"
                middle.button("Download PDF", disabled=True, width="stretch", help=f"The PDF could not be made: {exc}")
                st.caption(f"The PDF could not be made ({type(exc).__name__}: {exc}). The Word download still works.")
        else:
            save_column = middle                                        # no gap: Save moves left, the right cell stays empty
        save_column.button("☆ Save this search", on_click=save_current_search, width="stretch")
        
    with tabs["Articles"]:
        st.caption("Numbered as the summary refers to them. Links open the original article.")
        for number, article in enumerate(articles, start=1):
            st.markdown(article_card(number, article, tones[number - 1] if tones else None), unsafe_allow_html=True)

    if tones:
        with tabs["Sentiment"]:
            counts = pd.Series([(tone or {}).get("sentiment", "Not rated") for tone in tones]).value_counts()
            words = dict(zip(SENTIMENT_LABELS, SENTIMENT_WORDS.get(shown.get("language"), SENTIMENT_LABELS)))     # tone names in the chosen language
            columns = st.columns(3)
            for column, label in zip(columns, SENTIMENT_LABELS):
                column.metric(words[label], int(counts.get(label, 0)))
            chart = pd.DataFrame({"Articles": [int(counts.get(label, 0)) for label in SENTIMENT_LABELS]}, index=[words[label] for label in SENTIMENT_LABELS])
            st.bar_chart(chart, color=BLUE, sort=False)
            st.dataframe(pd.DataFrame([{"Article": index, "Title": article["title"],"Sentiment": (tone or {}).get("shown") or (tone or {}).get("sentiment", "Not rated"),
                                        "Reason": (tone or {}).get("reason", "")} for index, (article, tone) in enumerate(zip(articles, tones), start=1)]),
                         hide_index=True, width="stretch")
            st.caption("Indicative only: the tone is judged from each article's title and description by the model.")

    if result["trend"]:
        with tabs["Coverage trend"]:
            trend = pd.DataFrame(result["trend"]).set_index("Week")
            st.bar_chart(trend, color=CORAL, sort=False)
            st.caption("Number of matching articles NewsAPI reports for each week. Indicative: it depends on the query wording and the selected sources.")


# ------------------------------------------------------------------------------
# Page
# ------------------------------------------------------------------------------
st.markdown('<div class="hero"><span class="kicker">News research tool</span><h1>Get the <span class="hl">gist</span> of any news, in seconds.</h1>'
            '<p>Retrieve recent news on any company, industry or topic and get a grounded summary with its sources.</p>'
            '<div class="rule"></div></div>', unsafe_allow_html=True)

with st.form("search_form", border=False):
    query_col, button_col = st.columns([5, 1], vertical_alignment="bottom")
    query_col.text_input("Research query", key="query_text", max_chars=200,
                         placeholder="Company name, e.g. Reliance Industries" if mode == COMPANY_MODE else "Enter a company, industry, or market topic")
    submitted = button_col.form_submit_button("Get News", type="primary", width="stretch")

chips = st.columns([0.7] + [1] * len(EXAMPLES))
chips[0].markdown(f'<p style="margin:6px 0 0;color:{MUTED};font-size:.88rem;">Try:</p>', unsafe_allow_html=True)
for column, (label, text) in zip(chips[1:], EXAMPLES.items()):
    column.button(label, key=f"example_{label}", on_click=use_example, args=(text,), width="stretch", help=text)

if submitted or st.session_state.pop("run_requested", False):
    run_search()
if st.session_state.get("result"):
    render_result(st.session_state["result"])

st.markdown('<div class="foot">Gistwire · Powered by NewsAPI and AI language models. A learning project: summaries are not advice.</div>', unsafe_allow_html=True)
