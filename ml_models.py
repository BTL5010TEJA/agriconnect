import numpy as np
import xgboost as xgb
from sklearn.preprocessing import LabelEncoder
import joblib
import os

class CropPredictor:
    def __init__(self):
        self.model = None
        self.label_encoder = LabelEncoder()
        
        # Crop labels for training
        self.crops = ['rice', 'wheat', 'maize', 'chickpea', 'kidneybeans', 'pigeonpeas', 
                     'mothbeans', 'mungbean', 'blackgram', 'lentil', 'pomegranate', 
                     'banana', 'mango', 'grapes', 'watermelon', 'muskmelon', 'apple', 
                     'orange', 'papaya', 'coconut', 'cotton', 'jute', 'coffee']
        
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize and train the XGBoost model with synthetic data"""
        # Generate synthetic training data
        np.random.seed(42)
        n_samples = 2200
        
        # Create feature data
        N = np.random.uniform(0, 140, n_samples)
        P = np.random.uniform(5, 145, n_samples)
        K = np.random.uniform(5, 205, n_samples)
        temperature = np.random.uniform(8, 44, n_samples)
        humidity = np.random.uniform(14, 100, n_samples)
        ph = np.random.uniform(3.5, 9.5, n_samples)
        rainfall = np.random.uniform(20, 300, n_samples)
        
        X = np.column_stack([N, P, K, temperature, humidity, ph, rainfall])
        
        # Generate labels based on crop requirements
        y = []
        for i in range(n_samples):
            crop_idx = self._determine_crop(N[i], P[i], K[i], temperature[i], 
                                           humidity[i], ph[i], rainfall[i])
            y.append(self.crops[crop_idx])
        
        # Encode labels
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Train XGBoost model
        self.model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=8,
            learning_rate=0.1,
            random_state=42,
            objective='multi:softmax',
            num_class=len(self.crops)
        )
        self.model.fit(X, y_encoded)
    
    def _determine_crop(self, n, p, k, temp, hum, ph, rain):
        """Rule-based crop determination for synthetic data"""
        if temp < 20 and rain > 100:
            return 1  # wheat
        elif temp > 30 and rain > 200:
            return 0  # rice
        elif 20 <= temp <= 30 and rain < 100:
            return 2  # maize
        elif ph > 7 and temp > 25:
            return 11  # banana
        elif n > 80 and k > 80:
            return 20  # cotton
        elif temp > 28 and rain > 150:
            return 22  # coffee
        else:
            return np.random.randint(0, len(self.crops))
    
    def predict(self, nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall):
        """Predict the best crop for given conditions"""
        features = np.array([[nitrogen, phosphorus, potassium, temperature, 
                            humidity, ph, rainfall]])
        
        prediction = self.model.predict(features)
        probabilities = self.model.predict_proba(features)[0]
        
        crop = self.label_encoder.inverse_transform(prediction)[0]
        confidence = float(max(probabilities)) * 100
        
        # Get top 3 recommendations
        top_indices = np.argsort(probabilities)[-3:][::-1]
        recommendations = []
        for idx in top_indices:
            recommendations.append({
                'crop': self.crops[idx],
                'probability': float(probabilities[idx]) * 100
            })
        
        return {
            'crop': crop,
            'confidence': round(confidence, 2),
            'recommendations': recommendations
        }

class FertilizerRecommender:
    def __init__(self):
        self.fertilizer_db = {
            'rice': {'N': 80, 'P': 40, 'K': 40, 'fertilizers': ['Urea', 'DAP', 'MOP']},
            'wheat': {'N': 120, 'P': 60, 'K': 40, 'fertilizers': ['Urea', 'DAP', 'MOP']},
            'maize': {'N': 100, 'P': 50, 'K': 50, 'fertilizers': ['Urea', 'SSP', 'MOP']},
            'cotton': {'N': 150, 'P': 75, 'K': 75, 'fertilizers': ['Urea', 'DAP', 'MOP']},
            'sugarcane': {'N': 200, 'P': 80, 'K': 80, 'fertilizers': ['Urea', 'SSP', 'MOP']},
            'banana': {'N': 200, 'P': 100, 'K': 200, 'fertilizers': ['Urea', 'SSP', 'MOP']},
            'mango': {'N': 100, 'P': 50, 'K': 100, 'fertilizers': ['Urea', 'SSP', 'MOP']},
            'potato': {'N': 120, 'P': 80, 'K': 120, 'fertilizers': ['Urea', 'DAP', 'MOP']},
            'tomato': {'N': 150, 'P': 100, 'K': 100, 'fertilizers': ['NPK Complex', 'DAP']},
        }
    
    def recommend(self, crop_type, current_n, current_p, current_k, soil_type):
        """Recommend fertilizer based on crop and current NPK levels"""
        crop_type = crop_type.lower()
        
        # Get crop requirements or use defaults
        if crop_type in self.fertilizer_db:
            required = self.fertilizer_db[crop_type]
        else:
            required = {'N': 100, 'P': 50, 'K': 50, 'fertilizers': ['NPK Complex']}
        
        # Calculate deficiency
        n_deficit = max(0, required['N'] - current_n)
        p_deficit = max(0, required['P'] - current_p)
        k_deficit = max(0, required['K'] - current_k)
        
        # Determine fertilizer
        if n_deficit > p_deficit and n_deficit > k_deficit:
            fertilizer = 'Urea'
            npk_ratio = '46-0-0'
            rate = f"{n_deficit * 2} kg/hectare"
        elif p_deficit > k_deficit:
            fertilizer = 'DAP (Di-ammonium Phosphate)'
            npk_ratio = '18-46-0'
            rate = f"{p_deficit * 2.2} kg/hectare"
        elif k_deficit > 0:
            fertilizer = 'MOP (Muriate of Potash)'
            npk_ratio = '0-0-60'
            rate = f"{k_deficit * 1.7} kg/hectare"
        else:
            fertilizer = 'NPK Complex'
            npk_ratio = '19-19-19'
            rate = "50 kg/hectare (maintenance)"
        
        # Soil type adjustments
        soil_factor = 1.0
        if soil_type.lower() == 'sandy':
            soil_factor = 1.2
        elif soil_type.lower() == 'clay':
            soil_factor = 0.9
        
        return {
            'fertilizer': fertilizer,
            'npk_ratio': npk_ratio,
            'application_rate': rate,
            'n_deficit': round(n_deficit, 2),
            'p_deficit': round(p_deficit, 2),
            'k_deficit': round(k_deficit, 2),
            'required_n': required['N'],
            'required_p': required['P'],
            'required_k': required['K'],
            'soil_adjustment_factor': soil_factor
        }

class IrrigationScheduler:
    def __init__(self):
        self.crop_water_requirements = {
            'rice': {'daily': 8, 'frequency': 1},
            'wheat': {'daily': 5, 'frequency': 3},
            'maize': {'daily': 6, 'frequency': 2},
            'cotton': {'daily': 6.5, 'frequency': 3},
            'sugarcane': {'daily': 10, 'frequency': 2},
            'potato': {'daily': 5.5, 'frequency': 2},
            'tomato': {'daily': 5, 'frequency': 2},
            'banana': {'daily': 7, 'frequency': 2},
            'mango': {'daily': 4, 'frequency': 5},
        }
    
    def create_schedule(self, crop_type, soil_type, area, temperature, humidity):
        """Create irrigation schedule for next 30 days"""
        crop_type = crop_type.lower()
        
        # Get crop water requirement or use default
        if crop_type in self.crop_water_requirements:
            water_req = self.crop_water_requirements[crop_type]
        else:
            water_req = {'daily': 6, 'frequency': 3}
        
        # Calculate adjustments based on environment
        temp_factor = 1 + (temperature - 25) * 0.02  # Increase with temperature
        humidity_factor = 1 - (humidity - 60) * 0.005  # Decrease with humidity
        
        # Soil type adjustments
        soil_factor = 1.0
        if soil_type.lower() == 'sandy':
            soil_factor = 1.3  # Sandy soil needs more water
        elif soil_type.lower() == 'clay':
            soil_factor = 0.8  # Clay retains water
        elif soil_type.lower() == 'loamy':
            soil_factor = 1.0
        
        # Calculate water amount per irrigation (mm/day * area)
        base_water = water_req['daily'] * area * temp_factor * humidity_factor * soil_factor
        
        # Create 30-day schedule
        schedule = []
        for day in range(0, 30, water_req['frequency']):
            # Calculate duration in minutes (assuming 10 liters/minute flow rate)
            duration = int(base_water / 10)
            
            schedule.append({
                'day': day,
                'date': f"Day {day}",
                'water_amount': round(base_water, 2),
                'duration': duration
            })
        
        total_water = sum(s['water_amount'] for s in schedule)
        
        return {
            'schedule': schedule,
            'total_water': round(total_water, 2),
            'frequency': water_req['frequency'],
            'crop_type': crop_type,
            'adjustments': {
                'temperature_factor': round(temp_factor, 2),
                'humidity_factor': round(humidity_factor, 2),
                'soil_factor': soil_factor
            }
        }
