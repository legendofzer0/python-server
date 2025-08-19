import traceback

from fastapi import FastAPI

from tagGenerator import MealtagGenerator, WorkoutTagGenerator, UserTagGenerator
from  recommendations import generate_recommendations
app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/autoTag/meals/{meal_id}")
def auto_tag_meal(meal_id: int):
    # Call your function and pass the meal_id
    tags = MealtagGenerator(Meal_Id=meal_id)
    return {"data": tags}
@app.get("/autoTag/workouts/{workout_id}")
def auto_tag_workout(workout_id: int):
    tags = WorkoutTagGenerator(Workout_Id=workout_id)
    return {"data": tags}

@app.get("/autoTag/user/{user_id}")
def autoUserTagGenerater(user_id: int):
    tags = UserTagGenerator(user_id=user_id)
    return {"data": tags}

@app.get("/autoTag/recommendation/{user_id}")
def recommend_for_user(user_id: int):
    try:
        recommendations = generate_recommendations(user_id)
        return {"data": recommendations}
    except Exception as e:
        print(traceback.format_exc())
        return {"error": str(e)}