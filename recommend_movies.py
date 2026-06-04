import streamlit as st
import pickle 
import requests


# create title on the website
st.title("Movie Recommendtions System")

# import dataframe of movies: pickle.load(open("file_name", "rb"))
# we saved df in local with name "movies.pkl"
movies_df = pickle.load(open("movies.pkl", "rb"))

# store movie titles seperatly coz we're going to use them in selectbox
movie_titles = movies_df["title"]
# selectbox is a box in which all the movie title's are present and we have to choose movie from there
# st.selectbox(label, df)
movie_name = st.selectbox("Select Movie:", movie_titles)
# for finding other details of movie we will need movie_name

# we need similarity_matrix
# NOTE:WHY?instead of writing similarity matrix in fucntion movie_recommend write it here.
# import similarity matrix: pickle.load(open("file_name", "rb"))
similarity_matrix = pickle.load(open("similarity.pkl", "rb"))

# create a heplper funcion for fetching poster:
def poster_fetch(movie_id):
    # why are we using movie_id to fetch poster we could have used movie_name for that?
    # i did use movie_name to fetch poster_path using api but the result had many movies with similar movie name and we got many poster_path for single search
    # we had to fetch the 1st poster_path from these lists of poster_paths 
    # it was quite confusing. but movie_id is unique for each movie it gives only one poster_path
    
    
    # to fetch poster from tmdb and use them with movie name
    # my_api key to connect with tmdb
    my_api = st.secrets["TMDB_API_KEY"]
    #NOTE: for sharing, first use some privacy key to hide my_api
    search_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={my_api}"
    # use requests.get(url).json() to fetch meta data of  movies from server
    response = requests.get(search_url).json()
    # inside response there is poster_path.
    # we need to create poster url by concatanation of base_url + image_size + poster_path
    base_url = "https://image.tmdb.org/t/p/"
    image_size = "w500"
    poster_path = response["poster_path"]
    # if there is a movies which doesn't have poster_path with code below it given an error. instead it would return None
    
    if poster_path:
        poster_url = base_url + image_size + poster_path
        return poster_url
    return None



# create a helper function called "movie_recommend" which takes movie name as an input and returns a list which contains 5 similar movies names

def movie_recommend(movie_name):
    movie_names = [] # for movie_name
    poster_urls = [] # for poster_urls

    # from movie_name find index of movie
    # index = df[df["title"] == movie_name].index[0]
    movie_index = movies_df[movies_df["title"] == movie_name].index[0]

    # using movie_index find similarity array from similarity_matrix
    # use enumerate to have : index_of_movie, similarity_values
    # convert to list
    # use sorted(reverse = True, lambda x : x[1])
    # becoz of enumerate 2 values are present for each movie in list. 1st is index, 2nd is similarity value. 
    # we need to order the movies on the basis of similarity value. use lambda x : x[1], which tells to not choose index and choose similarity value
    # revserse = True -> orders the values from highest to lowest
    # take only 5 movie name: slice method -> [1:6]
    similarity_values = sorted(list(enumerate(similarity_matrix[movie_index])), reverse = True, key = lambda x : x[1])[1:6]
    # similarity_values is a list of tuples. each tuples comsist of index, similarity
    
    # iterate on similarity values
    for i in similarity_values:
        # i[0] reperesents movie_index in tuptle
        # movies_df.iloc[i[0]["title"]] gives movie name from index
        movie_names.append(movies_df.iloc[i[0]]["title"])
        poster_urls.append(poster_fetch(movies_df.iloc[i[0]]["id"]))
        # append result in L
    return movie_names, poster_urls

if st.button("recommendations", width = "stretch"):
    with st.spinner("Generating Recommendtions..."):
        # st.spinner() gives a spinning ux design. this shows that wait results are generayimg
        # if i click on st.button
        # five columns are genrated side by side
        names, posters = movie_recommend(movie_name)
        cols = st.columns(5) # cols contains 5 columns
        for i in range(len(names)): # in the list names if there are 5 items then len = 5. range(5)
            # we could have used range(5) but an error would have occured if there are less than 5 posters of a given recommendation
            with cols[i]: # for i = 1 -> cols[1] 1st column would be generated and with tells that text and image would be shown within this column
                st.write(names[i])
                st.image(posters[i])
        

