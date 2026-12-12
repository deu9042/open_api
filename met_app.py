# Open API Service - Explore Movies & Shows with the TVMaze Open API
# No API key required. Searc by topic/keyword and customize the number of results.

import re
import requests
import streamlit as st

SEARCH_URL = "https://api.tvmaze.com/search/shows"


@st.cache_data(ttl=3600)  # 1시간 동안 검색 결과 캐싱 (교수님 예제 패턴)
def search_shows(query):
    """Search movies/shows matching a keyword or topic."""
    resp = requests.get(
        SEARCH_URL,
        params={"q": query},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json() or []


def clean_html(raw_html):
    """Remove HTML tags (<p>, <b>, etc.) from API summary text."""
    if not raw_html:
        return "No summary available."
    return re.sub(r"<.*?>", "", raw_html).strip()


# ---------- Streamlit UI ----------
st.set_page_config(page_title="Explore Movies & Shows", layout="centered")
st.title("Explore Movies & Shows with Open API")
st.caption("Arts and Advanced Big Data | Open API Search Engine")

# 검색어(주제) 입력 및 결과 개수 슬라이더
query = st.text_input("Search for a topic, genre, or title", "space")
count = st.slider("How many results to show", 3, 12, 6)

if query.strip():
    try:
        results = search_shows(query.strip())
        # 이미지가 있는 작품만 필터링 후 사용자가 설정한 개수(count)만큼 자르기
        valid_shows = [
            item["show"] for item in results
            if item.get("show", {}).get("image")
        ][:count]

        if not valid_shows:
            st.info("No results found. Try another keyword, for example: space, love, detective, magic.")
        else:
            cols = st.columns(3)
            for i, show in enumerate(valid_shows):
                image_url = show["image"].get("medium") or show["image"].get("original")
                title = show.get("name", "Untitled")
                genres = ", ".join(show.get("genres") or []) or "General"
                premiered = (show.get("premiered") or "Unknown")[:4]
                rating = (show.get("rating") or {}).get("average")
                rating_text = f"{rating} / 10" if rating else "N/A"
                summary = clean_html(show.get("summary"))

                with cols[i % 3]:
                    st.image(image_url, use_container_width=True)
                    st.markdown(f"**{title} ({premiered})**")
                    st.write(f"Genre: {genres}")
                    st.write(f"Rating: {rating_text}")
                    with st.expander("Summary"):
                        st.write(summary)
                    if show.get("url"):
                        st.markdown(f"[View Details]({show['url']})")

    except requests.RequestException:
        st.error("Could not reach the movie database service right now. Please try again in a minute.")

st.caption("Data: TVMaze Public API (Open Access, CC BY-SA).")