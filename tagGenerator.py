from sklearn.feature_extraction.text import TfidfVectorizer
from db import get_connection

def generate_tags(description: str, max_tags: int = 5):
    description = description or ""
    vectorizer = TfidfVectorizer(max_features=max_tags, stop_words='english')
    vectorizer.fit([description])
    return vectorizer.get_feature_names_out().tolist()

def MealtagGenerator(Meal_Id: int):
    diet_type_map = {
        1: "veg",
        2: "nonveg",
        3: "vegan",
        4: "keto",
        5: "paleo"
    }

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM Diets WHERE Id = ?", (Meal_Id,))
        row = cursor.fetchone()
        if row:
            columns = [column[0] for column in cursor.description]
            meal_data = dict(zip(columns, row))

            description = meal_data.get("Description", "")
            tags = generate_tags(description)

            meal_type = meal_data.get("Type")
            if meal_type:
                type_tag = diet_type_map.get(meal_type, f"type_{meal_type}")
                tags.append(type_tag)

            calories = meal_data.get("Calories", 0)
            if calories < 300:
                tags.append("low_calorie")
            elif calories < 500:
                tags.append("medium_calorie")
            else:
                tags.append("high_calorie")

            return {"meal_data": meal_data, "tags": tags}
        else:
            return {"message": "No Result"}
    finally:
        cursor.close()
        conn.close()

def WorkoutTagGenerator(Workout_Id: int):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM Workouts WHERE Id = ?", (Workout_Id,))
        row = cursor.fetchone()
        if row:
            columns = [column[0] for column in cursor.description]
            workout_data = dict(zip(columns, row))

            description = workout_data.get("Description", "")
            tags = generate_tags(description)

            difficulty_map = {
                1: "very_easy",
                2: "easy",
                3: "medium",
                4: "hard",
                5: "very_hard"
            }
            difficulty_tag = difficulty_map.get(workout_data.get("DifficultyLevel"))
            if difficulty_tag:
                tags.append(difficulty_tag)

            duration = workout_data.get("DurationInMinutes", 0)
            if duration < 15:
                tags.append("short")
            elif duration < 45:
                tags.append("medium")
            else:
                tags.append("long")

            return {"workout_data": workout_data, "tags": tags}
        else:
            return {"message": "No Result"}
    finally:
        cursor.close()
        conn.close()

def UserTagGenerator(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM UserFitnessDetails WHERE id = ?", (user_id,))
        row = cursor.fetchone()

        if row:
            columns = [column[0] for column in cursor.description]
            user_data = dict(zip(columns, row))

            tags = []

            dob = user_data.get("DOB")
            if dob:
                from datetime import date
                today = date.today()
                if isinstance(dob, str):
                    dob = date.fromisoformat(dob)
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                if age < 25:
                    tags.append("young_adult")
                elif age < 40:
                    tags.append("adult")
                else:
                    tags.append("senior")

            gender_map = {
                0: "male",
                1: "female",
                2: "other"
            }
            gender_tag = gender_map.get(user_data.get("Gender"))
            if gender_tag:
                tags.append(gender_tag)

            height = user_data.get("Height", 0)
            weight = user_data.get("Weight", 0)
            if height > 0:
                bmi = weight / ((height / 100) ** 2)
                if bmi < 18.5:
                    tags.append("underweight")
                elif bmi < 25:
                    tags.append("normal_bmi")
                elif bmi < 30:
                    tags.append("overweight")
                else:
                    tags.append("obese")

            goal_map = {
                0: "stronger_body",
                1: "discipline",
                2: "fit_body",
                3: "self_esteem",
                4: "weight_loss"
            }
            goal_tag = goal_map.get(user_data.get("Goal"))
            if goal_tag:
                tags.append(goal_tag)

            exp_map = {
                0: "beginner",
                1: "intermediate",
                2: "expert"
            }
            exp_tag = exp_map.get(user_data.get("ExperienceLevel"))
            if exp_tag:
                tags.append(exp_tag)

            diet_map = {
                0: "veg",
                1: "non_veg",
                2: "vegan",
                3: "keto",
                4: "paleo"
            }
            diet_tag = diet_map.get(user_data.get("DietType"))
            if diet_tag:
                tags.append(diet_tag)

            notes = user_data.get("FitnessNotes") or ""
            conditions = user_data.get("MedicalConditions") or ""
            if notes:
                tags.append("has_fitness_notes")
            if conditions:
                tags.append("medical_conditions")

            return {"user_data": user_data, "tags": tags}
        else:
            return {"message": "No Result"}
    finally:
        cursor.close()
        conn.close()