# Importing essential libraries and modules

from flask import Flask, render_template, request, redirect, jsonify
from markupsafe import Markup
import numpy as np
import pandas as pd
from utils.disease import disease_dic
from utils.fertilizer import fertilizer_dic
import requests
import config
import pickle
import io
import torch
from torchvision import transforms
from PIL import Image
from utils.model import ResNet9
# ==============================================================================================

# -------------------------LOADING THE TRAINED MODELS -----------------------------------------------

# Loading plant disease classification model

disease_classes = ['Apple___Apple_scab',
                   'Apple___Black_rot',
                   'Apple___Cedar_apple_rust',
                   'Apple___healthy',
                   'Blueberry___healthy',
                   'Cherry_(including_sour)___Powdery_mildew',
                   'Cherry_(including_sour)___healthy',
                   'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
                   'Corn_(maize)___Common_rust_',
                   'Corn_(maize)___Northern_Leaf_Blight',
                   'Corn_(maize)___healthy',
                   'Grape___Black_rot',
                   'Grape___Esca_(Black_Measles)',
                   'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
                   'Grape___healthy',
                   'Orange___Haunglongbing_(Citrus_greening)',
                   'Peach___Bacterial_spot',
                   'Peach___healthy',
                   'Pepper,_bell___Bacterial_spot',
                   'Pepper,_bell___healthy',
                   'Potato___Early_blight',
                   'Potato___Late_blight',
                   'Potato___healthy',
                   'Raspberry___healthy',
                   'Soybean___healthy',
                   'Squash___Powdery_mildew',
                   'Strawberry___Leaf_scorch',
                   'Strawberry___healthy',
                   'Tomato___Bacterial_spot',
                   'Tomato___Early_blight',
                   'Tomato___Late_blight',
                   'Tomato___Leaf_Mold',
                   'Tomato___Septoria_leaf_spot',
                   'Tomato___Spider_mites Two-spotted_spider_mite',
                   'Tomato___Target_Spot',
                   'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
                   'Tomato___Tomato_mosaic_virus',
                   'Tomato___healthy']

disease_model_path = 'models/plant_disease_model.pth'
disease_model = ResNet9(3, len(disease_classes))
disease_model.load_state_dict(torch.load(
    disease_model_path, map_location=torch.device('cpu'), weights_only=False))
disease_model.eval()


# Loading crop recommendation model

crop_recommendation_model_path = 'models/RandomForest.pkl'
crop_recommendation_model = pickle.load(
    open(crop_recommendation_model_path, 'rb'))

# Loading crop market prices data
import os
_base = os.path.dirname(os.path.abspath(__file__))
crop_prices_df = pd.read_csv(os.path.join(_base, 'Data', 'crop_prices.csv'))


# =========================================================================================

# Custom functions for calculations


def weather_fetch(city_name):
    """
    Fetch and returns the temperature and humidity of a city
    :params: city_name
    :return: temperature, humidity
    """
    api_key = config.weather_api_key
    base_url = "http://api.openweathermap.org/data/2.5/weather?"

    complete_url = base_url + "appid=" + api_key + "&q=" + city_name
    try:
        response = requests.get(complete_url, timeout=10)
        x = response.json()

        if x.get("cod") == 200 and "main" in x:
            y = x["main"]

            temperature = round((y["temp"] - 273.15), 2)
            humidity = y["humidity"]
            return temperature, humidity
        else:
            return None
    except Exception:
        return None


def predict_image(img, model=disease_model):
    """
    Transforms image to tensor and predicts disease label
    :params: image
    :return: prediction (string)
    """
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.ToTensor(),
    ])
    image = Image.open(io.BytesIO(img))
    img_t = transform(image)
    img_u = torch.unsqueeze(img_t, 0)

    # Get predictions from model
    yb = model(img_u)
    # Pick index with highest probability
    _, preds = torch.max(yb, dim=1)
    prediction = disease_classes[preds[0].item()]
    # Retrieve the class label
    return prediction

# ===============================================================================================
# ------------------------------------ FLASK APP -------------------------------------------------


app = Flask(__name__)

# render home page


@ app.route('/')
def home():
    title = 'FarmAssist - Home'
    return render_template('index.html', title=title)

# render crop recommendation form page


@ app.route('/crop-recommend')
def crop_recommend():
    title = 'FarmAssist - Crop Recommendation'
    return render_template('crop.html', title=title)

# render fertilizer recommendation form page


@ app.route('/fertilizer')
def fertilizer_recommendation():
    title = 'FarmAssist - Fertilizer Suggestion'

    return render_template('fertilizer.html', title=title)

# render disease prediction input page




# ===============================================================================================

# RENDER PREDICTION PAGES

# render crop recommendation result page


@ app.route('/crop-predict', methods=['POST'])
def crop_prediction():
    title = 'FarmAssist - Crop Recommendation'

    if request.method == 'POST':
        N = int(request.form['nitrogen'])
        P = int(request.form['phosphorous'])
        K = int(request.form['pottasium'])
        ph = float(request.form['ph'])
        rainfall = float(request.form['rainfall'])

        # Try to get weather data from API via city
        city = request.form.get("city")
        weather_data = weather_fetch(city) if city else None

        if weather_data is not None:
            temperature, humidity = weather_data
        else:
            # Fallback to manually entered temperature and humidity
            temperature = float(request.form.get('temperature', 25))
            humidity = float(request.form.get('humidity', 70))

        data = np.array([[N, P, K, temperature, humidity, ph, rainfall]])
        my_prediction = crop_recommendation_model.predict(data)
        final_prediction = my_prediction[0]

        # Lookup market price for predicted crop (case-insensitive)
        price_info = {}
        price_row = crop_prices_df[crop_prices_df['crop'].str.lower() == final_prediction.lower()]
        if not price_row.empty:
            price_info = {
                'min_price': int(price_row['min_price'].values[0]),
                'max_price': int(price_row['max_price'].values[0]),
                'unit': price_row['unit'].values[0],
                'best_season': price_row['best_season'].values[0],
                'profit_margin': price_row['profit_margin'].values[0]
            }

        return render_template('crop-result.html', prediction=final_prediction,
                               price_info=price_info, title=title)

# render fertilizer recommendation result page


@ app.route('/fertilizer-predict', methods=['POST'])
def fert_recommend():
    title = 'FarmAssist - Fertilizer Suggestion'

    crop_name = str(request.form['cropname']).strip().lower()
    N = int(request.form['nitrogen'])
    P = int(request.form['phosphorous'])
    K = int(request.form['pottasium'])
    farm_size = float(request.form.get('farmsize', 1.0))

    fertilizer_data_path = os.path.join(_base, 'Data', 'fertilizer.csv')
    df = pd.read_csv(fertilizer_data_path)

    if crop_name not in df['Crop'].values:
        crop_name = 'rice'  # fallback to avoid IndexError if user doesn't select a valid crop

    nr = df[df['Crop'] == crop_name]['N'].iloc[0]
    pr = df[df['Crop'] == crop_name]['P'].iloc[0]
    kr = df[df['Crop'] == crop_name]['K'].iloc[0]

    n = nr - N
    p = pr - P
    k = kr - K
    temp = {abs(n): "N", abs(p): "P", abs(k): "K"}
    max_value = temp[max(temp.keys())]
    if max_value == "N":
        if n < 0:
            key = 'NHigh'
        else:
            key = "Nlow"
    elif max_value == "P":
        if p < 0:
            key = 'PHigh'
        else:
            key = "Plow"
    else:
        if k < 0:
            key = 'KHigh'
        else:
            key = "Klow"

    response = Markup(str(fertilizer_dic[key]))

    # ---- Dosage Calculator ----
    # Standard fertilizer application rates per acre (kg/acre)
    dosage_map = {
        'NHigh':  {'fertilizer_name': 'Avoid Nitrogen - Use Potassium Sulphate', 'rate_per_acre': 0,   'nutrient': 'Nitrogen',   'direction': 'Too High'},
        'Nlow':   {'fertilizer_name': 'Urea (46% N)',                            'rate_per_acre': 55,  'nutrient': 'Nitrogen',   'direction': 'Too Low'},
        'PHigh':  {'fertilizer_name': 'Avoid Phosphorus - Use Organic Matter',   'rate_per_acre': 0,   'nutrient': 'Phosphorus', 'direction': 'Too High'},
        'Plow':   {'fertilizer_name': 'Single Super Phosphate (SSP)',            'rate_per_acre': 50,  'nutrient': 'Phosphorus', 'direction': 'Too Low'},
        'KHigh':  {'fertilizer_name': 'Avoid Potassium - Reduce Fertilization',  'rate_per_acre': 0,   'nutrient': 'Potassium',  'direction': 'Too High'},
        'Klow':   {'fertilizer_name': 'Muriate of Potash (MOP)',                 'rate_per_acre': 40,  'nutrient': 'Potassium',  'direction': 'Too Low'},
    }
    d = dosage_map.get(key, {})
    quantity_kg = round(d.get('rate_per_acre', 0) * farm_size, 1)
    dosage = {
        'farm_size': farm_size,
        'nutrient': d.get('nutrient', '-'),
        'direction': d.get('direction', '-'),
        'fertilizer_name': d.get('fertilizer_name', '-'),
        'rate_per_acre': d.get('rate_per_acre', 0),
        'quantity_kg': quantity_kg,
    }

    return render_template('fertilizer-result.html', recommendation=response,
                           dosage=dosage, title=title)

# render disease prediction result page


@app.route('/disease-predict', methods=['GET', 'POST'])
def disease_prediction():
    title = 'FarmAssist - Disease Detection'

    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files.get('file')
        if not file:
            return render_template('disease.html', title=title)
        try:
            img = file.read()

            prediction = predict_image(img)

            prediction = Markup(str(disease_dic[prediction]))
            return render_template('disease-result.html', prediction=prediction, title=title)
        except:
            pass
    return render_template('disease.html', title=title)


# ===============================================================================================
# Weather API endpoint for live weather widget

@app.route('/weather')
def get_weather():
    """Returns current weather + 3-day forecast for a given city as JSON."""
    city = request.args.get('city', '')
    if not city:
        return jsonify({'error': 'No city provided'}), 400

    city = city.strip()
    api_key = config.weather_api_key
    try:
        # Current weather
        current_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        current_resp = requests.get(current_url, timeout=10).json()

        # OpenWeatherMap returns cod as int 200 for weather endpoint
        if str(current_resp.get('cod')) != '200':
            return jsonify({'error': 'City not found', 'detail': current_resp.get('message', '')}), 404

        # 5-day / 3-hour forecast
        forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric&cnt=24"
        forecast_resp = requests.get(forecast_url, timeout=10).json()

        # Pick one reading per day (every 8 entries = 24 hours)
        daily = []
        seen_dates = set()
        for item in forecast_resp.get('list', []):
            date = item['dt_txt'].split(' ')[0]
            if date not in seen_dates:
                seen_dates.add(date)
                daily.append({
                    'date': date,
                    'temp': round(item['main']['temp']),
                    'description': item['weather'][0]['description'].title(),
                    'icon': item['weather'][0]['icon']
                })
            if len(daily) == 3:
                break

        result = {
            'city': current_resp['name'],
            'current_temp': round(current_resp['main']['temp']),
            'humidity': current_resp['main']['humidity'],
            'description': current_resp['weather'][0]['description'].title(),
            'icon': current_resp['weather'][0]['icon'],
            'forecast': daily
        }
        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ===============================================================================================
if __name__ == '__main__':
    app.run(debug=False)
