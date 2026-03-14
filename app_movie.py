import streamlit as st
import requests
import time

# --- CONFIGURATION ---
# Your OMDb API Key
API_KEY = "8fe23aa6"  
BASE_URL = "http://www.omdbapi.com/"

# --- PAGE SETUP ---
st.set_page_config(
    page_title="CineSearch",
    page_icon="🎬",
    layout="wide"
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
        font-weight: bold;
        border-radius: 8px;
    }
    /* Simple styling for the metric cards */
    [data-testid="stMetricValue"] {
        font-size: 28px;
    }
</style>
""", unsafe_allow_html=True)

# --- FUNCTIONS ---
def fetch_movie(movie_name):
    try:
        # 1. Try Exact Match
        params = {'t': movie_name, 'apikey': API_KEY}
        response = requests.get(BASE_URL, params=params)
        data = response.json()
        
        if data.get("Response") == "True":
            return data
        
        # 2. Smart Search Fallback (if exact title fails)
        params = {'s': movie_name, 'apikey': API_KEY}
        response = requests.get(BASE_URL, params=params)
        data = response.json()
        
        if data.get("Response") == "True":
            return {"Search_Results": data.get("Search")}
            
        return None
    except Exception:
        return None

# --- MAIN UI ---
st.title("🎬 CineSearch")

# Session state for search history
if 'history' not in st.session_state:
    st.session_state['history'] = []

# Sidebar
with st.sidebar:
    st.header("📂 Search History")
    if not st.session_state['history']:
        st.write("No movies searched yet.")
    else:
        for movie in reversed(st.session_state['history'][-10:]):
            st.text(f"• {movie}")
    
    st.divider()
    if st.button("Clear History"):
        st.session_state['history'] = []
        st.rerun()

# Search Input Area
col1, col2 = st.columns([3, 1])
with col1:
    user_input = st.text_input("Enter Movie Name:", placeholder="Ex: K.G.F: Chapter 1, Avengers...")
with col2:
    st.write(" ") # Padding
    st.write(" ") 
    search_clicked = st.button("🔍 Search")

# --- APP LOGIC ---
if search_clicked and user_input:
    with st.spinner(f"Fetching data for '{user_input}'..."):
        time.sleep(0.8) # Smooth transition delay
        result = fetch_movie(user_input)

    if result is None:
        st.error("❌ Movie not found! Please check the spelling.")
    
    elif "Search_Results" in result:
        st.warning(f"⚠️ Exact match not found. Did you mean:")
        for item in result["Search_Results"][:3]:
            st.write(f"🎥 **{item['Title']}** ({item['Year']})")

    else:
        # Success! 
        st.balloons()
        
        # Update history
        if result['Title'] not in st.session_state['history']:
            st.session_state['history'].append(result['Title'])

        # Display Result
        col_img, col_info = st.columns([1, 2])
        
        with col_img:
            if result.get('Poster') != "N/A":
                st.image(result['Poster'], use_container_width=True)
            else:
                st.info("No Poster Available")

        with col_info:
            st.header(f"{result['Title']} ({result['Year']})")
            
            # Key Metrics
            m1, m2, m3 = st.columns(3)
            m1.metric("⭐ Rating", result.get('imdbRating', "N/A"))
            m2.metric("⏱ Runtime", result.get('Runtime', "N/A"))
            m3.metric("📅 Released", result.get('Released', "N/A"))
            
            st.divider()
            st.markdown(f"**🎭 Genre:** {result.get('Genre')}")
            st.markdown(f"**🎬 Director:** {result.get('Director')}")
            st.markdown(f"**👥 Cast:** {result.get('Actors')}")
            st.info(f"📝 **Plot:** {result.get('Plot')}")