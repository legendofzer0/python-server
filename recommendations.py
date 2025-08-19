import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from db import get_connection

def tokanize_data(user_id):
    db = get_connection()

    user_query = """
    SELECT ut.UserDetailId, t.Name as TagName
    FROM UserTags ut
    JOIN Tags t ON ut.TagId = t.Id
    WHERE ut.UserDetailId = ?
    """

    meal_query = """
    SELECT d.Id as MealId, t.Name as TagName
    FROM Diets d
    JOIN MealTags mt ON d.Id = mt.MealId
    JOIN Tags t ON mt.TagId = t.Id
    """

    workout_query = """
    SELECT w.Id as WorkoutId, t.Name as TagName
    FROM Workouts w
    JOIN WorkoutTags wt ON w.Id = wt.WorkoutId
    JOIN Tags t ON wt.TagId = t.Id
    """

    user_df = pd.read_sql(user_query, db, params=[user_id])
    meal_df = pd.read_sql(meal_query, db)
    workout_df = pd.read_sql(workout_query, db)

    db.close()
    return user_df, meal_df, workout_df

def generate_recommendations(user_id, top_n=5):
    user_df, meal_df, workout_df = tokanize_data(user_id)

    if user_df.empty:
        raise ValueError(f"No tags found for user {user_id}")
    if meal_df.empty or workout_df.empty:
        raise ValueError("Meals or workouts data is empty")

    user_tags = " ".join(user_df['TagName'].tolist())

    meal_docs = meal_df.groupby('MealId')['TagName'].apply(lambda x: " ".join(x)).reset_index()
    workout_docs = workout_df.groupby('WorkoutId')['TagName'].apply(lambda x: " ".join(x)).reset_index()

    vectorizer = CountVectorizer()
    all_docs = [user_tags] + meal_docs['TagName'].tolist() + workout_docs['TagName'].tolist()
    vectors = vectorizer.fit_transform(all_docs)

    user_vec = vectors[0]
    meal_vecs = vectors[1:1+len(meal_docs)]
    workout_vecs = vectors[1+len(meal_docs):]

    meal_sims = cosine_similarity(user_vec, meal_vecs).flatten()
    workout_sims = cosine_similarity(user_vec, workout_vecs).flatten()

    top_meals_idx = meal_sims.argsort()[::-1][:top_n]
    top_workouts_idx = workout_sims.argsort()[::-1][:top_n]

    recommended_meals = meal_docs.iloc[top_meals_idx][['MealId', 'TagName']].to_dict(orient='records')
    recommended_workouts = workout_docs.iloc[top_workouts_idx][['WorkoutId', 'TagName']].to_dict(orient='records')

    return {
        "user_id": user_id,
        "recommended_meals": recommended_meals,
        "recommended_workouts": recommended_workouts
    }
