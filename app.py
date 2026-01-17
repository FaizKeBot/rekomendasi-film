import streamlit as st
import pickle
import pandas as pd
import requests
import gzip
import os
import io

# --- 1. KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Movie Recommender AI",
    page_icon="🍿",
    layout="wide"
)

# --- 2. CSS CUSTOM (Desain Berwarna & Modern) ---
st.markdown("""
<style>
    /* Latar belakang gradasi neon cinematic */
    .stApp {
        background: rgb(2,0,36);
        background: linear-gradient(90deg, rgba(2,0,36,1) 0%, rgba(9,9,121,1) 35%, rgba(0,212,255,1) 100%);
        color: white;
    }
    
    /* Judul Utama */
    .title-text {
        font-size: 50px;
        font-weight: bold;
        color: #FFFFFF;
        text-align: center;
        text-shadow: 3px 3px 5px #000000;
        margin-bottom: 20px;
    }
    
    /* Judul Film di bawah poster */
    .movie-text {
        color: white;
        text-align: center;
        font-weight: bold;
        margin-top: 10px;
        font-size: 14px;
    }
    
    /* Tombol Rekomendasi */
    div.stButton > button {
        background-color: #FF4B4B;
        color: white;
        width: 100%;
        height: 50px;
        border-radius: 10px;
        font-size: 18px;
        font-weight: bold;
        border: 2px solid white;
        transition: 0.3s;
    }
    div.stButton > button:hover {
        background-color: #FF0000;
        border-color: #FFFF00;
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True)

# --- 3. FUNGSI LOGIKA ---

def fetch_poster(movie_id):
    """Mengambil poster film menggunakan API TMDB"""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US"
    try:
        data = requests.get(url).json()
        poster_path = data['poster_path']
        return "https://image.tmdb.org/t/p/w500/" + poster_path
    except:
        return "https://via.placeholder.com/500x750?text=No+Poster"

def recommend(movie):
    """Mencari 5 film serupa berdasarkan similarity matrix"""
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_movies_posters.append(fetch_poster(movie_id))
        
    return recommended_movies, recommended_movies_posters

# --- 4. LOAD DATA (MENGGABUNGKAN FILE SPLIT) ---

@st.cache_resource
def load_data():
    # 1. Load data dictionary film
    try:
        movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
        movies_df = pd.DataFrame(movies_dict)
    except Exception as e:
        st.error(f"Gagal memuat movie_dict.pkl: {e}")
        st.stop()

    # 2. Menggabungkan potongan file similarity_part_x.gz
    compressed_data = b""
    part_num = 1
    
    while True:
        file_part = f'similarity_part_{part_num}.gz'
        if os.path.exists(file_part):
            with open(file_part, 'rb') as f:
                compressed_data += f.read()
            part_num += 1
        else:
            break
    
    if not compressed_data:
        st.error("File similarity_part tidak ditemukan! Pastikan file berada di folder yang sama.")
        st.stop()

    # 3. Decompress dan Load Matrix
    try:
        decompressed_data = gzip.decompress(compressed_data)
        similarity_matrix = pickle.load(io.BytesIO(decompressed_data))
    except Exception as e:
        st.error(f"Gagal memproses matriks similarity: {e}")
        st.stop()
        
    return movies_df, similarity_matrix

# Inisialisasi data
movies, similarity = load_data()

# --- 5. TAMPILAN UTAMA (UI) ---

st.markdown('<p class="title-text">🎬 MOVIE RECOMMENDATION SYSTEM 🍿</p>', unsafe_allow_html=True)
st.markdown("<h5 style='text-align: center; color: #dcdcdc;'>Cari film favoritmu dan biarkan AI kami bekerja!</h5>", unsafe_allow_html=True)
st.divider()

# Layout Sidebar/Input
col_input, col_display = st.columns([1, 3])

with col_input:
    st.markdown("### 🔍 Filter Pencarian")
    selected_movie_name = st.selectbox(
        'Pilih judul film:',
        movies['title'].values
    )
    
    st.write("---")
    if st.button('🚀 REKOMENDASIKAN!'):
        do_recommend = True
    else:
        do_recommend = False

# Layout Hasil di Kolom Kanan
if do_recommend:
    with st.spinner('Menganalisis konten film...'):
        names, posters = recommend(selected_movie_name)
        
        st.success(f"Rekomendasi terbaik berdasarkan film **{selected_movie_name}**:")
        
        cols = st.columns(5)
        for i in range(5):
            with cols[i]:
                st.image(posters[i], use_container_width=True)
                st.markdown(f'<p class="movie-text">{names[i]}</p>', unsafe_allow_html=True)
else:
    with col_display:
        st.markdown("""
        <div style='text-align: center; padding-top: 50px; opacity: 0.7;'>
            <h1 style='font-size: 80px;'>🍿</h1>
            <h2>Silakan pilih film di sebelah kiri</h2>
            <p>Sistem akan mencari kesamaan berdasarkan genre, aktor, dan sinopsis cerita.</p>
        </div>
        """, unsafe_allow_html=True)