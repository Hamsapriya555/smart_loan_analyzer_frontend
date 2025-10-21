import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')

# ML Libraries
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib

# Geospatial libraries
import math

@dataclass
class SourceAttribution:
    """Result from ML-based source attribution"""
    stubble_burning_pct: float
    vehicular_pct: float
    industrial_pct: float
    dust_construction_pct: float
    other_pct: float
    confidence_score: float
    feature_importance: Dict[str, float]

class PollutionSourceMLModel:
    """
    ML Regression-based model for Delhi pollution source attribution
    """

    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_names = []
        self.delhi_center = (28.6475, 77.3000)

        # Initialize models for each source type
        self.source_types = [
            'stubble_burning', 'vehicular', 'industrial',
            'dust_construction', 'other'
        ]

        for source in self.source_types:
            self.models[source] = GradientBoostingRegressor(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42
            )
            self.scalers[source] = StandardScaler()

    def haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points on Earth"""
        R = 6371  # Earth's radius in km

        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))

        return R * c

    def calculate_bearing(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate bearing between two points"""
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

        dlon = lon2 - lon1
        y = math.sin(dlon) * math.cos(lat2)
        x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)

        bearing = math.atan2(y, x)
        return (math.degrees(bearing) + 360) % 360

    def extract_features(self, data: Dict) -> np.ndarray:
        """
        Extract engineered features from raw input data
        """
        features = {}

        # Air Quality Features
        pm25 = data['air_quality_data'][0]['pollutants']['pm25']
        features['pm25'] = pm25
        features['pm25_log'] = np.log1p(pm25)
        features['pm25_squared'] = pm25 ** 2

        # Meteorological Features
        met_data = data['meteorological_data']
        features['temperature'] = met_data['temperature_celsius']
        features['humidity'] = met_data['humidity_percent']
        features['wind_speed'] = met_data['wind_speed_kph']
        features['wind_direction'] = met_data['wind_direction_degrees']
        features['pressure'] = met_data['pressure_hpa']
        features['precipitation'] = met_data['precipitation_mm']

        # Wind vector components
        wind_rad = math.radians(met_data['wind_direction_degrees'])
        features['wind_u'] = met_data['wind_speed_kph'] * math.cos(wind_rad)
        features['wind_v'] = met_data['wind_speed_kph'] * math.sin(wind_rad)

        # Temporal Features
        timestamp = datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
        features['hour'] = timestamp.hour
        features['day_of_year'] = timestamp.timetuple().tm_yday
        features['month'] = timestamp.month
        features['is_winter'] = 1 if timestamp.month in [10, 11, 12, 1, 2] else 0
        features['is_peak_hour'] = 1 if timestamp.hour in [7, 8, 9, 18, 19, 20] else 0

        # Fire Event Features
        fire_events = data['satellite_data']['fire_events']
        fire_features = self.process_fire_events(fire_events, met_data['wind_direction_degrees'])
        features.update(fire_features)

        # Derived atmospheric features
        features['stability_indicator'] = features['temperature'] / (features['wind_speed'] + 0.1)
        features['pollution_potential'] = (features['humidity'] * features['pressure']) / (features['temperature'] + 273.15)

        return np.array([features[name] for name in self.feature_names]) if self.feature_names else np.array(list(features.values()))

    def process_fire_events(self, fire_events: List[Dict], wind_direction: float) -> Dict:
        """Process fire events into meaningful features"""
        fire_features = {
            'total_fires': len(fire_events),
            'total_radiative_power': 0,
            'avg_fire_distance': 0,
            'fires_in_wind_direction': 0,
            'max_radiative_power': 0,
            'weighted_fire_influence': 0
        }

        if not fire_events:
            return fire_features

        distances = []
        aligned_fires = 0
        total_power = 0
        weighted_influence = 0
        max_power = 0

        for fire in fire_events:
            # Distance from Delhi
            distance = self.haversine_distance(
                self.delhi_center[0], self.delhi_center[1],
                fire['location']['latitude'], fire['location']['longitude']
            )
            distances.append(distance)

            power = fire['radiative_power_mw']
            total_power += power
            max_power = max(max_power, power)

            # Check if fire is in wind direction (±30 degrees)
            bearing = self.calculate_bearing(
                fire['location']['latitude'], fire['location']['longitude'],
                self.delhi_center[0], self.delhi_center[1]
            )

            angle_diff = abs(wind_direction - bearing)
            angle_diff = min(angle_diff, 360 - angle_diff)

            if angle_diff <= 30:
                aligned_fires += 1

            # Weight fire influence by power and inverse distance
            influence = power / (distance + 1)
            weighted_influence += influence

        fire_features.update({
            'total_radiative_power': total_power,
            'avg_fire_distance': np.mean(distances) if distances else 0,
            'fires_in_wind_direction': aligned_fires,
            'max_radiative_power': max_power,
            'weighted_fire_influence': weighted_influence
        })

        return fire_features

    def generate_synthetic_dataset(self, n_samples: int = 5000) -> pd.DataFrame:
        """
        Generate synthetic training dataset with realistic patterns
        """
        np.random.seed(42)
        data = []

        for i in range(n_samples):
            # Generate base features
            month = np.random.randint(1, 13)
            hour = np.random.randint(0, 24)
            is_winter = 1 if month in [10, 11, 12, 1, 2] else 0

            # Weather conditions
            temp = np.random.normal(25, 10) + (5 * is_winter)
            humidity = np.random.normal(60, 20)
            wind_speed = np.random.exponential(8)
            wind_direction = np.random.uniform(0, 360)
            pressure = np.random.normal(1010, 10)
            precipitation = np.random.exponential(2) if np.random.random() < 0.3 else 0

            # Fire events (more in winter)
            n_fires = np.random.poisson(3 * (1 + is_winter))
            total_fire_power = np.random.exponential(200) * n_fires
            fires_in_wind = np.random.binomial(n_fires, 0.3)

            # Generate source contributions based on realistic patterns
            if is_winter and wind_direction > 270 and wind_direction < 330 and total_fire_power > 100:
                # High stubble burning scenario
                stubble_burning = np.random.normal(60, 15)
                vehicular = np.random.normal(20, 8)
                industrial = np.random.normal(10, 5)
                dust_construction = np.random.normal(5, 3)
            elif hour in [7, 8, 9, 18, 19, 20]:
                # Traffic peak hours
                stubble_burning = np.random.normal(15, 10)
                vehicular = np.random.normal(50, 15)
                industrial = np.random.normal(20, 10)
                dust_construction = np.random.normal(10, 5)
            elif wind_speed < 3 and humidity < 40:
                # Dust conditions
                stubble_burning = np.random.normal(10, 8)
                vehicular = np.random.normal(25, 10)
                industrial = np.random.normal(15, 8)
                dust_construction = np.random.normal(40, 15)
            else:
                # Mixed conditions
                stubble_burning = np.random.normal(25, 15)
                vehicular = np.random.normal(35, 15)
                industrial = np.random.normal(25, 10)
                dust_construction = np.random.normal(15, 8)

            # Normalize to sum to 100%
            total = stubble_burning + vehicular + industrial + dust_construction
            other = max(0, 100 - total)

            if total > 0:
                stubble_burning = max(0, stubble_burning / total * (100 - other))
                vehicular = max(0, vehicular / total * (100 - other))
                industrial = max(0, industrial / total * (100 - other))
                dust_construction = max(0, dust_construction / total * (100 - other))

            # Calculate PM2.5 based on contributions and conditions
            base_pm25 = (
                stubble_burning * 2.5 +
                vehicular * 1.8 +
                industrial * 2.0 +
                dust_construction * 1.5 +
                other * 1.0
            )

            # Add weather effects
            weather_factor = (humidity / 100) * (1 / (wind_speed + 0.1)) * (pressure / 1000)
            pm25 = base_pm25 * weather_factor + np.random.normal(0, 20)
            pm25 = max(10, pm25)  # Minimum realistic PM2.5

            sample = {
                'pm25': pm25,
                'pm25_log': np.log1p(pm25),
                'pm25_squared': pm25**2,
                'temperature': temp,
                'humidity': humidity,
                'wind_speed': wind_speed,
                'wind_direction': wind_direction,
                'pressure': pressure,
                'precipitation': precipitation,
                'wind_u': wind_speed * math.cos(math.radians(wind_direction)),
                'wind_v': wind_speed * math.sin(math.radians(wind_direction)),
                'hour': hour,
                'day_of_year': np.random.randint(1, 366),
                'month': month,
                'is_winter': is_winter,
                'is_peak_hour': 1 if hour in [7, 8, 9, 18, 19, 20] else 0,
                'total_fires': n_fires,
                'total_radiative_power': total_fire_power,
                'avg_fire_distance': np.random.uniform(50, 300),
                'fires_in_wind_direction': fires_in_wind,
                'max_radiative_power': np.random.exponential(300),
                'weighted_fire_influence': total_fire_power / (np.random.uniform(100, 300)),
                'stability_indicator': temp / (wind_speed + 0.1),
                'pollution_potential': (humidity * pressure) / (temp + 273.15),
                # Targets
                'stubble_burning_pct': stubble_burning,
                'vehicular_pct': vehicular,
                'industrial_pct': industrial,
                'dust_construction_pct': dust_construction,
                'other_pct': other
            }

            data.append(sample)

        return pd.DataFrame(data)

    def train(self, df: pd.DataFrame = None) -> Dict[str, float]:
        """
        Train the ML models on the dataset
        """
        if df is None:
            print("Generating synthetic training dataset...")
            df = self.generate_synthetic_dataset()

        # Separate features and targets
        target_cols = [f'{source}_pct' for source in self.source_types]
        feature_cols = [col for col in df.columns if col not in target_cols]

        self.feature_names = feature_cols
        X = df[feature_cols].values

        results = {}

        print("Training individual source models...")
        for source in self.source_types:
            y = df[f'{source}_pct'].values

            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            # Scale features
            X_train_scaled = self.scalers[source].fit_transform(X_train)
            X_test_scaled = self.scalers[source].transform(X_test)

            # Train model
            self.models[source].fit(X_train_scaled, y_train)

            # Evaluate
            y_pred = self.models[source].predict(X_test_scaled)
            r2 = r2_score(y_test, y_pred)
            mae = mean_absolute_error(y_test, y_pred)

            results[source] = {'r2': r2, 'mae': mae}
            print(f"{source}: R² = {r2:.3f}, MAE = {mae:.2f}%")

        return results

    def predict(self, data: Dict) -> SourceAttribution:
        """
        Predict source attribution for new data
        """
        # Extract features
        features = self.extract_features(data)

        if len(self.feature_names) > 0 and len(features) != len(self.feature_names):
            # Pad or truncate features to match training
            if len(features) < len(self.feature_names):
                features = np.pad(features, (0, len(self.feature_names) - len(features)))
            else:
                features = features[:len(self.feature_names)]

        features = features.reshape(1, -1)

        predictions = {}
        feature_importance = {}

        # Get predictions from each model
        for source in self.source_types:
            # Scale features
            features_scaled = self.scalers[source].transform(features)

            # Predict
            pred = self.models[source].predict(features_scaled)[0]
            predictions[source] = max(0, pred)  # Ensure non-negative

            # Get feature importance for this prediction
            if hasattr(self.models[source], 'feature_importances_'):
                importance = self.models[source].feature_importances_
                for i, feat_name in enumerate(self.feature_names[:len(importance)]):
                    if feat_name not in feature_importance:
                        feature_importance[feat_name] = 0
                    feature_importance[feat_name] += importance[i] / len(self.source_types)

        # Normalize predictions to sum to 100%
        total_pred = sum(predictions.values())
        if total_pred > 0:
            for source in predictions:
                predictions[source] = (predictions[source] / total_pred) * 100

        # Calculate confidence based on prediction consistency
        confidence = min(100, max(0, 100 - np.std(list(predictions.values())) * 2))

        return SourceAttribution(
            stubble_burning_pct=predictions['stubble_burning'],
            vehicular_pct=predictions['vehicular'],
            industrial_pct=predictions['industrial'],
            dust_construction_pct=predictions['dust_construction'],
            other_pct=predictions['other'],
            confidence_score=confidence,
            feature_importance=dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:10])
        )

    def save_model(self, filepath: str):
        """Save trained models and scalers"""
        model_data = {
            'models': self.models,
            'scalers': self.scalers,
            'feature_names': self.feature_names,
            'source_types': self.source_types
        }
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")

    def load_model(self, filepath: str):
        """Load trained models and scalers"""
        model_data = joblib.load(filepath)
        self.models = model_data['models']
        self.scalers = model_data['scalers']
        self.feature_names = model_data['feature_names']
        self.source_types = model_data['source_types']
        print(f"Model loaded from {filepath}")

# Usage example
def main():
    # Initialize and train the model
    model = PollutionSourceMLModel()

    print("Training ML-based pollution source attribution model...")
    training_results = model.train()

    # Test with sample data
    sample_data = {
        "timestamp": "2025-01-15T08:30:00Z",  # Winter morning
        "air_quality_data": [
            {
                "location": {"latitude": 28.6475, "longitude": 77.3000},
                "pollutants": {"pm25": 285.5}
            }
        ],
        "meteorological_data": {
            "location": {"latitude": 28.6475, "longitude": 77.3000},
            "temperature_celsius": 12.5,
            "humidity_percent": 75.0,
            "wind_speed_kph": 6.2,
            "wind_direction_degrees": 295.0,  # NW wind
            "precipitation_mm": 0.0,
            "pressure_hpa": 1015.3
        },
        "satellite_data": {
            "fire_events": [
                {"location": {"latitude": 30.7046, "longitude": 76.8159}, "radiative_power_mw": 650.0},
                {"location": {"latitude": 30.2988, "longitude": 75.8427}, "radiative_power_mw": 420.5},
                {"location": {"latitude": 29.9457, "longitude": 76.8180}, "radiative_power_mw": 380.0}
            ]
        }
    }

    # Make prediction
    result = model.predict(sample_data)

    print("\n" + "="*60)
    print("ML-BASED POLLUTION SOURCE ATTRIBUTION RESULTS")
    print("="*60)
    print(f"Stubble Burning:     {result.stubble_burning_pct:.1f}%")
    print(f"Vehicular Emissions: {result.vehicular_pct:.1f}%")
    print(f"Industrial Sources:  {result.industrial_pct:.1f}%")
    print(f"Dust/Construction:   {result.dust_construction_pct:.1f}%")
    print(f"Other Sources:       {result.other_pct:.1f}%")
    print(f"\nModel Confidence:    {result.confidence_score:.1f}/100")

    print(f"\nTop Contributing Features:")
    for feature, importance in list(result.feature_importance.items())[:5]:
        print(f"  {feature}: {importance:.3f}")

if __name__ == "__main__":
    main()