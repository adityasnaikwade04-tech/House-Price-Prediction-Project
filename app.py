from flask import Flask, render_template, request
import pandas as pd
import joblib
import os

print("Running app from:", __file__)


template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=template_dir)
app.config['TEMPLATES_AUTO_RELOAD'] = True



def predict_price(area, bedrooms, bath, balcony, location, area_type, availability, material_furnish):
    
    price = float(area) * 1000 
    if bedrooms:
        price += int(bedrooms) * 50000
    if bath:
        price += int(bath) * 30000
    if balcony:
        price += int(balcony) * 20000
    
    # Add some modifiers based on location
    location_factor = {"less_than_10": 1.2, "10_to_25": 1.0, "more_than_25": 0.8}
    price *= location_factor.get(location, 1)

    # Area type factor example
    area_type_factor = {
        "Super built-up Area": 1.3,
        "Built-up Area": 1.1,
        "Plot Area": 0.9,
        "Carpet Area": 1.0
    }
    price *= area_type_factor.get(area_type, 1)

    # Availability factor
    availability_factor = {
        "Ready To Move": 1.1,
        "Under Construction": 0.9,
        "Immediate Possession": 1.0
    }
    price *= availability_factor.get(availability, 1)

    # Material and furnish factor
    material_furnish_factor = {
        "good_fully": 1.3,
        "medium_semi": 1.1,
        "basic_unfurnished": 0.8
    }
    price *= material_furnish_factor.get(material_furnish, 1)

    return round(price, 2)

@app.route('/')
def home():
    return render_template('index.html')  

@app.route('/predict', methods=['POST'])
def predict():
    # Extract form data
    area = request.form.get('area')
    bedrooms = request.form.get('bedrooms')
    bath = request.form.get('bath')
    balcony = request.form.get('balcony')
    location = request.form.get('location')
    area_type = request.form.get('area_type')
    availability = request.form.get('availability') 
    material_furnish = request.form.get('material_furnish')

    # Validate inputs (you can add more robust validation)
    if not area or not area.isdigit():
        prediction_text = "Please enter a valid area."
        return render_template('index.html', prediction_text=prediction_text)

    # Make prediction
    predicted_price = predict_price(area, bedrooms, bath, balcony, location, area_type, availability, material_furnish)

    prediction_text = f"Estimated House Price: ₹ {predicted_price}"
    return render_template('index.html', prediction_text=prediction_text)

if __name__ == '__main__':
    app.run(debug=True)
