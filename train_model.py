from flask import Flask, render_template, request
import pandas as pd
import joblib
import os

# Print app path for debug
print("Running app from:", __file__)

# Setup Flask
template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=template_dir)
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Load the trained model
model = joblib.load('house_price_model.pkl')

# Home page
@app.route('/')
def home():
    return render_template('index.html')

# Predict route
@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get form data
        area = request.form.get('area')
        bedrooms = request.form.get('bedrooms')
        bath = request.form.get('bath')
        balcony = request.form.get('balcony')
        location = request.form.get('location')
        area_type = request.form.get('area_type')
        availability = request.form.get('availability')
        material_furnish = request.form.get('material_furnish')

        # Validate area input
        if not area or not area.isdigit():
            prediction_text = "Please enter a valid area."
            return render_template('index.html', prediction_text=prediction_text)

        # Prepare input DataFrame for model
        input_df = pd.DataFrame([{
            'area': float(area),
            'bedrooms': int(bedrooms),
            'bath': int(bath),
            'balcony': int(balcony),
            'location': location,
            'area_type': area_type,
            'availability': availability,
            'society': 'Unknown'  # Default society
        }])

        # Predict base price using the model
        base_price = model.predict(input_df)[0]

        # Apply custom factors
        location_factor = {"less_than_10": 1.2, "10_to_25": 1.0, "more_than_25": 0.8}
        area_type_factor = {
            "Super built-up Area": 1.3,
            "Built-up Area": 1.1,
            "Plot Area": 0.9,
            "Carpet Area": 1.0
        }
        availability_factor = {
            "Ready To Move": 1.1,
            "Under Construction": 0.9,
            "Immediate Possession": 1.0
        }
        material_furnish_factor = {
            "good_fully": 1.3,
            "medium_semi": 1.1,
            "basic_unfurnished": 0.8
        }

        # Apply factors
        price = base_price
        price *= location_factor.get(location, 1)
        price *= area_type_factor.get(area_type, 1)
        price *= availability_factor.get(availability, 1)
        price *= material_furnish_factor.get(material_furnish, 1)

        prediction_text = f"Estimated House Price: ₹ {round(price, 2)}"

    except Exception as e:
        prediction_text = f"Error in prediction: {str(e)}"

    return render_template('index.html', prediction_text=prediction_text)

# Run the app
if __name__ == '__main__':
    app.run(debug=True)
