import pandas as pd
import re

CSV_PATH = "../dataset_rotten_tomatoes/movie_clean.csv"
OUTPUT_FILE = "cine_kb.pl"

# -------------------------
# Utility
# -------------------------
def atomize(s):
    if not isinstance(s, str) or not s.strip():
        return "unknown"
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    if not s:
        s = "unknown"
    if s[0].isdigit():
        return f"'{s}'"
    return s

def split_field(value):
    if pd.isna(value):
        return []
    return [v.strip() for v in str(value).split(",") if v.strip()]

def get_rating_category(rating):
    if pd.isna(rating):
        return "unknown"
    rating = int(round(rating))
    if rating >= 85:
        return "excellent"
    elif rating >= 70:
        return "good"
    elif rating >= 50:
        return "average"
    else:
        return "poor"

def get_decade(year):
    if pd.isna(year):
        return "unknown"
    year = int(year)
    return f"decade_{(year // 10) * 10}s"

def write_list(items):
    if not items:
        return "[]"
    return "[" + ", ".join(items) + "]"

# -------------------------
# Dataset processing
# -------------------------
def process_movie(row):
    title = atomize(row.get("movie_title", ""))
    if title == "unknown":
        return None

    directors = [atomize(d) for d in split_field(row.get("directors"))]
    actors = [atomize(a) for a in split_field(row.get("actors"))[:10]]
    genres = [atomize(g) for g in split_field(row.get("genres"))]

    year = int(row["release_year"]) if pd.notna(row.get("release_year")) else 0
    runtime = int(row["runtime"]) if pd.notna(row.get("runtime")) else 0
    aud = int(round(row["audience_rating"])) if pd.notna(row.get("audience_rating")) else 0
    tom = int(round(row["tomatometer_rating"])) if pd.notna(row.get("tomatometer_rating")) else 0
    decade = get_decade(year)
    quality = get_rating_category((aud + tom) / 2 if (aud > 0 and tom > 0) else 0)

    return {
        "title": title,
        "directors": directors,
        "actors": actors,
        "genres": genres,
        "year": year,
        "runtime": runtime,
        "aud": aud,
        "tom": tom,
        "decade": decade,
        "quality": quality
    }

# -------------------------
# KB writer
# -------------------------
def write_kb(movies, f):
    f.write(":- discontiguous directed_by/2.\n")
    f.write(":- discontiguous has_actor/2.\n")
    f.write(":- discontiguous has_genre/2.\n")
    f.write(":- discontiguous released/2.\n")
    f.write(":- discontiguous runtime/2.\n")
    f.write(":- discontiguous audience_rating/2.\n")
    f.write(":- discontiguous tomatometer_rating/2.\n")
    f.write(":- discontiguous decade/2.\n")
    f.write(":- discontiguous audience_category/2.\n")
    f.write(":- discontiguous tomatometer_category/2.\n")

    for m in movies:
        main_dir = m['directors'][0] if m['directors'] else 'unknown'
        f.write(f"directed_by({m['title']}, {main_dir}).\n")
    for m in movies:
        for d in m["directors"]:
            f.write(f"directed_by({m['title']}, {d}).\n")
    for m in movies:
        for a in m["actors"]:
            f.write(f"has_actor({m['title']}, {a}).\n")
    for m in movies:
        for g in m["genres"]:
            f.write(f"has_genre({m['title']}, {g}).\n")
    for m in movies:
        f.write(f"released({m['title']}, {m['year']}).\n")
    for m in movies:
        f.write(f"runtime({m['title']}, {m['runtime']}).\n")
    for m in movies:
        f.write(f"audience_rating({m['title']}, {m['aud']}).\n")
    for m in movies:
        f.write(f"tomatometer_rating({m['title']}, {m['tom']}).\n")
    for m in movies:
        f.write(f"decade({m['title']}, {m['decade']}).\n")
    for m in movies:
        f.write(f"audience_category({m['title']}, {get_rating_category(m['aud'])}).\n")
    for m in movies:
        f.write(f"tomatometer_category({m['title']}, {get_rating_category(m['tom'])}).\n")

    f.write("elem(X,[X|_]).\n")
    f.write("elem(X,[_|T]) :- elem(X,T).\n")

    f.write("same_director(T1,T2) :- directed_by(T1,D), directed_by(T2,D), T1 \\= T2.\n")
    f.write("same_genre(T1,T2,G) :- has_genre(T1,G), has_genre(T2,G), T1 \\= T2.\n")
    f.write("same_decade(T1,T2) :- decade(T1,D), decade(T2,D), T1 \\= T2.\n")
    f.write("similar_audience_rating(T1,T2) :- audience_category(T1,C), audience_category(T2,C), T1 \\= T2.\n")
    f.write("actor_worked_with_director(A,D,F) :- has_actor(F,A), directed_by(F,D).\n")
    f.write("actor_worked_with_actor(A1,A2,F) :- has_actor(F,A1), has_actor(F,A2), A1 \\= A2.\n")
    f.write("similar_movie(T1,T2) :- same_decade(T1,T2), similar_audience_rating(T1,T2), (same_director(T1,T2) ; same_genre(T1,T2,_)), T1 \\= T2.\n")

    f.write("mood_genres(happy,[action,adventure,comedy,animation,fantasy,musical,romance]).\n")
    f.write("mood_genres(sad,[comedy,family,animation,musical,romance,fantasy]).\n")
    f.write("mood_genres(excited,[action,thriller,horror,sci_fi,adventure,mystery,crime]).\n")
    f.write("mood_genres(relaxed,[comedy,romance,animation,family,musical,fantasy]).\n")
    f.write("mood_genres(thoughtful,[drama,mystery,biography,history,documentary,war,crime]).\n")
    f.write("mood_genres(scared,[horror,thriller,mystery]).\n")

    f.write("quality_threshold(excellent,85).\n")
    f.write("quality_threshold(good,70).\n")
    f.write("quality_threshold(average,50).\n")
    f.write("quality_threshold(any,0).\n")

    f.write("recommended_movie(Mood,Quality,MaxR,Film) :- mood_genres(Mood,LG), has_genre(Film,G), elem(G,LG), runtime(Film,R), R > 0, R =< MaxR, quality_threshold(Q,Th), (Q=Quality ; Quality=any), audience_rating(Film,AR), AR >= Th.\n")
    f.write("recommended_movie(Mood,Quality,MaxR,Film) :- mood_genres(Mood,LG), has_genre(Film,G), elem(G,LG), runtime(Film,R), R > 0, R =< MaxR, quality_threshold(Q,Th), (Q=Quality ; Quality=any), tomatometer_rating(Film,TR), TR >= Th.\n")


def generate_kb():
    df = pd.read_csv(CSV_PATH)
    movies = []
    for _, row in df.iterrows():
        m = process_movie(row)
        if m:
            movies.append(m)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        write_kb(movies, f)

    print(f"KB generata: {OUTPUT_FILE} (film: {len(movies)})")

if __name__ == "__main__":
    generate_kb()
