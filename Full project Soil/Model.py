from flask import Flask, request, render_template, jsonify
import joblib
import pandas as pd
import numpy as np

# Flask app
app = Flask(__name__)
model = joblib.load('rf_crop_recommendation_model11.pkl')
scaler = joblib.load('scaler.pkl')
label_encoder = joblib.load('label_encoder.pkl')

# Create reverse mapping from encoded labels to crop names
crop_dict = {i: crop for i, crop in enumerate(label_encoder.classes_)}
# Define crop dictionary (replace with your actual crop mapping)
# This should match the classes your model was trained on

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/crop", methods=["GET", "POST"])
def crop_prediction():
    if request.method == "POST":
        try:
            print("Form received!")  # Debugging
            print("Form data:", request.form)  # Debugging

            # Get input values
            temperature = request.form["temperature"]
            humidity = request.form["humidity"]
            ph = request.form["ph"]
            rainfall = request.form["rainfall"]

            print(f"Raw Inputs: {temperature}, {humidity}, {ph}, {rainfall}")  # Debugging

            # Check if any field is empty
            if not all([temperature, humidity, ph, rainfall]):
                return render_template("crop.html", error_text="All fields are required.")

            # Convert to float (handling invalid inputs)
            try:
                temperature = float(temperature)
                humidity = float(humidity)
                ph = float(ph)
                rainfall = float(rainfall)
            except ValueError:
                return render_template("crop.html", error_text="Invalid input. Please enter numeric values.")

            print(f"Converted Inputs: {temperature}, {humidity}, {ph}, {rainfall}")  # Debugging

            # Validate input ranges
            if not (-50 <= temperature <= 50):
                return render_template("crop.html", error_text="Temperature must be between -50 and 50.")
            if not (0 <= humidity <= 100):
                return render_template("crop.html", error_text="Humidity must be between 0 and 100.")
            if not (0 <= ph <= 14):
                return render_template("crop.html", error_text="pH must be between 0 and 14.")
            if not (0 <= rainfall <= 300):
                return render_template("crop.html", error_text="Rainfall must be between 0 and 300 mm.")

            # Create DataFrame with correct column names
            input_data = pd.DataFrame([[temperature, humidity, ph, rainfall]], 
                                      columns=["temperature", "humidity", "ph", "rainfall"])  # Match training column names

            # Predict crop
            prediction = model.predict(input_data)[0]
            predicted_crop = crop_dict.get(prediction, "Unknown Crop")

            print(f"Predicted Crop: {predicted_crop}")  # Debugging

            return render_template("crop.html", prediction_text=f"Crop you can grow: {predicted_crop}")

        except Exception as e:
            print("Exception:", e)  # Debugging
            return render_template("crop.html", error_text=f"Error: {str(e)}")

    return render_template("crop.html")

@app.route("/real_time_data")
def realtimedata():
    return render_template("realtimedata.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['temperature', 'humidity', 'ph', 'rainfall']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
            
        # Create input DataFrame
        input_data = pd.DataFrame([[data['temperature'], data['humidity'], data['ph'], data['rainfall']]], 
                                columns=["temperature", "humidity", "ph", "rainfall"])
        
        # Get prediction probabilities
        probabilities = model.predict_proba(input_data)[0]
        
        # Get top 3 predictions
        top3_indices = np.argsort(probabilities)[-3:][::-1]
        top3_crops = [crop_dict[i] for i in top3_indices]
        top3_probs = [probabilities[i] for i in top3_indices]
        
        return jsonify({
            'prediction': top3_crops[0],
            'confidence': float(top3_probs[0]),
            'alternatives': top3_crops[1:]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    app.run(debug=True)