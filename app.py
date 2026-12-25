import streamlit as st
from datetime import datetime
from agent import fetch_articles, build_digest, save_digest

st.set_page_config(page_title="Daily Tech News Digest", page_icon="📰", layout="wide")
st.title("📰 Daily Technology News Digest")
st.caption("Five RSS sources → recent stories → five-bullet digest → brand post ideas")

with st.sidebar:
    st.subheader("RSS sources")
    st.write("TechCrunch · The Verge · Ars Technica · WIRED · MIT Technology Review")
    st.divider()
    st.write("Local model: Qwen2.5-0.5B-Instruct")
    st.write("No OpenAI API key or Ollama required.")
    st.caption("First run downloads the model from Hugging Face.")

date = st.date_input("Digest date", value=datetime.now().date())
if st.button("Generate today's digest", type="primary"):
    try:
        with st.status("Running the agent...", expanded=True) as status:
            st.write("1. Reading five RSS feeds...")
            articles, feed_status = fetch_articles()
            st.write(f"2. Retrieved {len(articles)} unique articles.")
            st.write("3. Asking the local model to write the digest...")
            digest = build_digest(articles[:1], date.strftime("%Y-%m-%d"))
            path = save_digest(digest, date.strftime("%Y-%m-%d"))
            status.update(label="Digest complete", state="complete", expanded=False)
        st.session_state["digest"] = digest
        st.session_state["path"] = str(path)
        st.session_state["articles"] = articles
        st.session_state["feed_status"] = feed_status
    except Exception as exc:
        st.error(f"{type(exc).__name__}: {exc}")

if st.session_state.get("feed_status"):
    st.subheader("Feed collection report")
    st.dataframe(st.session_state["feed_status"], use_container_width=True, hide_index=True)
if st.session_state.get("digest"):
    st.subheader("Five-bullet digest")
    st.markdown(st.session_state["digest"])
    st.caption(f"Saved to {st.session_state['path']}")
    st.download_button("Download Markdown", st.session_state["digest"],
                       file_name=f"tech-digest-{date}.md", mime="text/markdown")
if st.session_state.get("articles"):
    with st.expander(f"View retrieved articles ({len(st.session_state['articles'])})"):
        for a in st.session_state["articles"]:
            st.markdown(f"**{a['title']}** — {a['source']}")
            st.caption(a["published"].strftime("%Y-%m-%d %H:%M UTC"))
            st.markdown(f"[Read original article]({a['link']})")
            st.divider()
