import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization, GRU
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam
import joblib
import warnings
import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
warnings.filterwarnings('ignore')

@dataclass
class ForecastResult:
    """Results from pollution forecasting"""
    forecast_hours: List[int]
    pm25_forecast: List[float]
    pm10_forecast: List[float]
    aqi_forecast: List[int]
    confidence_intervals: Dict[str, Tuple[List[float], List[float]]]
    alert_level: str
    recommendations: List[str]

class DelhiPollutionForecaster:
    """
    Advanced LSTM-based pollution forecasting model for Delhi
    """

    def __init__(self, sequence_length=72, forecast_horizon=24):
        """
        Initialize the forecasting model

        Parameters:
        sequence_length (int): Hours of historical data to use (default: 72 hours)
        forecast_horizon (int): Hours to forecast ahead (default: 24 hours)
        """
        self.sequence_length = sequence_length
        self.forecast_horizon = forecast_horizon
        self.model = None
        self.scaler_features = MinMaxScaler()
        self.scaler_target = MinMaxScaler()
        self.feature_columns = None
        self.target_columns = ['pm25', 'pm10', 'aqi']
        self.is_trained = False

        # Delhi coordinates for weather simulation
        self.delhi_lat = 28.6475
        self.delhi_lon = 77.3000

        # AQI calculation breakpoints (India standards)
        self.aqi_breakpoints = {
            'pm25': [(0, 30, 0, 50), (31, 60, 51, 100), (61, 90, 101, 200),
                    (91, 120, 201, 300), (121, 250, 301, 400), (251, 500, 401, 500)],
            'pm10': [(0, 50, 0, 50), (51, 100, 51, 100), (101, 250, 101, 200),
                    (251, 350, 201, 300), (351, 430, 301, 400), (431, 600, 401, 500)]
        }

    def calculate_aqi(self, pm25: float, pm10: float) -> int:
        """Calculate AQI based on PM2.5 and PM10 values"""
        def calculate_sub_aqi(concentration, pollutant):
            breakpoints = self.aqi_breakpoints[pollutant]
            for bp_lo, bp_hi, aqi_lo, aqi_hi in breakpoints:
                if bp_lo <= concentration <= bp_hi:
                    return ((aqi_hi - aqi_lo) / (bp_hi - bp_lo)) * (concentration - bp_lo) + aqi_lo
            return 500  # Beyond scale

        pm25_aqi = calculate_sub_aqi(pm25, 'pm25')
        pm10_aqi = calculate_sub_aqi(pm10, 'pm10')

        return int(max(pm25_aqi, pm10_aqi))

    def generate_synthetic_dataset(self, n_days=365, start_date='2024-01-01'):
        """
        Generate comprehensive synthetic pollution and weather dataset
        """
        print("🔄 Generating synthetic pollution and weather dataset...")

        # Create hourly timestamps
        timestamps = pd.date_range(start=start_date, periods=n_days*24, freq='H')
        n_samples = len(timestamps)

        # Initialize dataframe
        data = pd.DataFrame({
            'timestamp': timestamps,
            'hour': timestamps.hour,
            'day_of_week': timestamps.dayofweek,
            'month': timestamps.month,
            'day_of_year': timestamps.dayofyear
        })

        # Add derived temporal features
        data['is_weekend'] = (data['day_of_week'] >= 5).astype(int)
        data['is_winter'] = ((data['month'] <= 2) | (data['month'] >= 11)).astype(int)
        data['is_peak_hour'] = data['hour'].isin([7, 8, 9, 18, 19, 20]).astype(int)
        data['is_night'] = data['hour'].isin([22, 23, 0, 1, 2, 3, 4, 5]).astype(int)

        print("🌡️ Generating weather patterns...")

        # Generate realistic weather patterns
        # Base temperature with seasonal variation
        day_of_year_norm = data['day_of_year'] / 365.25 * 2 * np.pi
        seasonal_temp = 15 * np.cos(day_of_year_norm - np.pi/3)  # Peak in summer
        daily_temp_cycle = 8 * np.cos((data['hour'] - 14) / 24 * 2 * np.pi)  # Peak at 2 PM

        data['temperature'] = (
            25 +  # Base temperature
            seasonal_temp +
            daily_temp_cycle +
            np.random.normal(0, 3, n_samples)
        )

        # Humidity (inversely correlated with temperature)
        seasonal_humidity = 20 * np.cos(day_of_year_norm)
        daily_humidity_cycle = 15 * np.cos((data['hour'] - 6) / 24 * 2 * np.pi)  # Peak at 6 AM

        data['humidity'] = np.clip(
            60 + seasonal_humidity + daily_humidity_cycle +
            np.random.normal(0, 10, n_samples), 20, 95
        )

        # Wind speed (higher during day, seasonal patterns)
        seasonal_wind = 2 * np.cos(day_of_year_norm + np.pi/2)  # Higher in spring/autumn
        daily_wind_cycle = 3 * np.cos((data['hour'] - 15) / 24 * 2 * np.pi)  # Peak afternoon

        data['wind_speed'] = np.clip(
            8 + seasonal_wind + daily_wind_cycle +
            np.random.exponential(3, n_samples), 0, 25
        )

        # Wind direction (prevailing NW winds in winter)
        base_wind_direction = np.where(
            data['is_winter'],
            np.random.normal(295, 30, n_samples),  # NW winds in winter
            np.random.uniform(0, 360, n_samples)   # Variable in other seasons
        )
        data['wind_direction'] = base_wind_direction % 360

        # Atmospheric pressure
        seasonal_pressure = 5 * np.cos(day_of_year_norm)
        data['pressure'] = 1013 + seasonal_pressure + np.random.normal(0, 8, n_samples)

        # Precipitation (more in monsoon - July-September)
        monsoon_prob = np.where(data['month'].isin([7, 8, 9]), 0.3, 0.1)
        has_rain = np.random.random(n_samples) < monsoon_prob
        data['precipitation'] = np.where(
            has_rain,
            np.random.exponential(5),
            0
        )

        # Visibility (reduced during high pollution and rain)
        base_visibility = np.random.normal(8000, 2000, n_samples)
        data['visibility'] = np.clip(base_visibility, 1000, 15000)

        print("💨 Generating pollution patterns...")

        # Generate PM2.5 with realistic patterns
        base_pm25 = []

        for idx, row in data.iterrows():
            # Base pollution level
            pollution_base = 50

            # Seasonal effects (higher in winter)
            if row['is_winter']:
                pollution_base += 80  # Stubble burning + lower dispersion

            # Daily cycle (higher during peak hours)
            if row['is_peak_hour']:
                pollution_base += 40  # Traffic emissions

            # Night accumulation (lower wind dispersion)
            if row['is_night']:
                pollution_base += 20

            # Weekend effect (slightly lower)
            if row['is_weekend']:
                pollution_base -= 15

            # Weather effects
            # Wind speed effect (higher wind = better dispersion)
            wind_effect = -2 * row['wind_speed']

            # Humidity effect (higher humidity = worse dispersion)
            humidity_effect = 1.5 * (row['humidity'] - 50)

            # Temperature inversion effect
            temp_effect = 30 * (1 / (row['temperature'] + 0.1)) if row['temperature'] < 15 else 0

            # Rain effect (washout)
            rain_effect = -5 * row['precipitation']

            # Combine all effects
            pm25_value = (
                pollution_base +
                wind_effect +
                humidity_effect +
                temp_effect +
                rain_effect +
                np.random.normal(0, 25)
            )

            base_pm25.append(max(10, pm25_value))  # Minimum realistic value

        data['pm25'] = base_pm25

        # Add temporal persistence (pollution tends to persist)
        for i in range(1, len(data)):
            persistence_factor = 0.7
            data.loc[i, 'pm25'] = (
                persistence_factor * data.loc[i-1, 'pm25'] +
                (1 - persistence_factor) * data.loc[i, 'pm25']
            )

        # Generate PM10 (typically 1.5-2x PM2.5)
        data['pm10'] = data['pm25'] * np.random.uniform(1.3, 2.2, n_samples)

        # Calculate AQI
        data['aqi'] = [self.calculate_aqi(pm25, pm10) for pm25, pm10 in
                      zip(data['pm25'], data['pm10'])]

        # Add other pollutants
        data['so2'] = np.random.uniform(5, 25, n_samples) + data['pm25'] * 0.1
        data['no2'] = np.random.uniform(15, 60, n_samples) + data['pm25'] * 0.2
        data['co'] = np.random.uniform(20, 100, n_samples) + data['pm25'] * 0.3
        data['o3'] = np.random.uniform(10, 80, n_samples) + (40 - data['pm25']) * 0.1  # Inverse relation
        data['nh3'] = np.random.uniform(10, 50, n_samples)

        # Select features for modeling
        self.feature_columns = [
            'pm25', 'pm10', 'so2', 'no2', 'co', 'o3', 'nh3',  # Pollutants
            'temperature', 'humidity', 'wind_speed', 'wind_direction',
            'pressure', 'precipitation', 'visibility',  # Weather
            'hour', 'day_of_week', 'month', 'is_weekend',
            'is_winter', 'is_peak_hour', 'is_night'  # Temporal
        ]

        print(f"✅ Generated {len(data)} samples with {len(self.feature_columns)} features")
        print(f"📊 PM2.5 range: {data['pm25'].min():.1f} - {data['pm25'].max():.1f} μg/m³")
        print(f"📊 AQI range: {data['aqi'].min()} - {data['aqi'].max()}")

        return data

    def create_sequences(self, data):
        """
        Create sequences for LSTM training
        """
        print("🔄 Creating LSTM sequences...")

        # Separate features and targets
        feature_data = data[self.feature_columns].values
        target_data = data[['pm25', 'pm10', 'aqi']].values

        # Scale the data
        feature_data_scaled = self.scaler_features.fit_transform(feature_data)
        target_data_scaled = self.scaler_target.fit_transform(target_data)

        # Create sequences
        X, y = [], []

        for i in range(self.sequence_length, len(feature_data_scaled) - self.forecast_horizon + 1):
            # Input sequence (past data)
            X.append(feature_data_scaled[i-self.sequence_length:i])

            # Output sequence (future targets)
            if self.forecast_horizon == 1:
                y.append(target_data_scaled[i])
            else:
                y.append(target_data_scaled[i:i+self.forecast_horizon])

        X = np.array(X)
        y = np.array(y)

        print(f"📐 Sequence shapes - X: {X.shape}, y: {y.shape}")

        return X, y

    def build_model(self, input_shape, output_shape):
        """
        Build advanced LSTM architecture
        """
        print("🏗️ Building LSTM model architecture...")

        model = Sequential([
            # First LSTM layer
            LSTM(128, return_sequences=True, input_shape=input_shape,
                dropout=0.2, recurrent_dropout=0.2),
            BatchNormalization(),

            # Second LSTM layer
            LSTM(64, return_sequences=True, dropout=0.2, recurrent_dropout=0.2),
            BatchNormalization(),

            # Third LSTM layer (no return sequences for final layer)
            LSTM(32, dropout=0.2, recurrent_dropout=0.2),
            BatchNormalization(),

            # Dense layers
            Dense(50, activation='relu'),
            Dropout(0.3),
            Dense(25, activation='relu'),
            Dropout(0.2),
            Dense(output_shape, activation='linear')  # Linear for regression
        ])

        # Compile with custom loss and metrics
        model.compile(
            optimizer=Adam(learning_rate=0.001, clipnorm=1.0),
            loss='huber',  # Robust to outliers
            metrics=['mae', 'mse']
        )

        print("✅ Model architecture built successfully")
        print(f"📊 Total parameters: {model.count_params():,}")

        return model

    def train(self, data=None, validation_split=0.2, epochs=100, batch_size=32):
        """
        Train the LSTM forecasting model
        """
        if data is None:
            print("📊 No data provided, generating synthetic dataset...")
            data = self.generate_synthetic_dataset(n_days=365)

        print("🚀 Starting model training...")

        # Create sequences
        X, y = self.create_sequences(data)

        # Split data (time series split - no shuffle)
        split_idx = int(len(X) * (1 - validation_split))
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]

        print(f"📊 Training samples: {X_train.shape[0]}")
        print(f"📊 Validation samples: {X_val.shape[0]}")

        # Build model
        input_shape = (X_train.shape[1], X_train.shape[2])  # (sequence_length, features)

        if len(y_train.shape) == 3:  # Multi-step forecast
            output_shape = y_train.shape[1] * y_train.shape[2]  # forecast_horizon * targets
            y_train = y_train.reshape(y_train.shape[0], -1)
            y_val = y_val.reshape(y_val.shape[0], -1)
        else:  # Single-step forecast
            output_shape = y_train.shape[1]  # number of targets

        self.model = self.build_model(input_shape, output_shape)

        # Callbacks for training
        callbacks = [
            EarlyStopping(
                monitor='val_loss',
                patience=15,
                restore_best_weights=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=8,
                min_lr=0.0001,
                verbose=1
            ),
            ModelCheckpoint(
                'best_pollution_model.keras',
                monitor='val_loss',
                save_best_only=True,
                verbose=1
            )
        ]

        # Train the model
        print("🏋️ Training in progress...")
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1,
            shuffle=False  # Important for time series
        )

        self.is_trained = True
        print("✅ Model training completed!")

        # Plot training history
        self.plot_training_history(history)

        # Evaluate model
        self.evaluate_model(X_val, y_val)

        return history

    def predict(self, data, steps_ahead=None):
        """
        Make pollution forecasts
        """
        if not self.is_trained:
            raise ValueError("❌ Model must be trained before making predictions!")

        if steps_ahead is None:
            steps_ahead = self.forecast_horizon

        print(f"🔮 Making pollution forecast for {steps_ahead} hours ahead...")

        # Prepare input sequence
        feature_data = data[self.feature_columns].values
        feature_data_scaled = self.scaler_features.transform(feature_data)

        # Get the last sequence
        last_sequence = feature_data_scaled[-self.sequence_length:].reshape(1, self.sequence_length, -1)

        # Make prediction
        prediction_scaled = self.model.predict(last_sequence, verbose=0)

        # Handle different output shapes
        if len(prediction_scaled.shape) == 2 and prediction_scaled.shape[1] > 3:
            # Multi-step forecast - reshape
            n_targets = 3  # pm25, pm10, aqi
            prediction_scaled = prediction_scaled.reshape(-1, steps_ahead, n_targets)

        # Inverse transform predictions
        if len(prediction_scaled.shape) == 3:
            # Multi-step forecast
            predictions = []
            for i in range(steps_ahead):
                pred_step = self.scaler_target.inverse_transform(
                    prediction_scaled[0, i, :].reshape(1, -1)
                )
                predictions.append(pred_step[0])
            predictions = np.array(predictions)
        else:
            # Single-step forecast
            predictions = self.scaler_target.inverse_transform(prediction_scaled)

        return predictions

    def forecast_pollution(self, current_data=None, include_confidence=True):
        """
        Generate comprehensive pollution forecast with analysis
        """
        if not self.is_trained:
            print("🔄 Training model with synthetic data...")
            self.train()

        if current_data is None:
            # Generate sample current conditions
            print("📊 Generating sample current conditions...")
            sample_data = self.generate_synthetic_dataset(n_days=4)  # 4 days for sequence
            current_data = sample_data.tail(self.sequence_length)

        # Make forecast
        predictions = self.predict(current_data)

        # Extract forecasts
        if len(predictions.shape) == 1:
            # Single-step forecast
            pm25_forecast = [float(predictions[0])]
            pm10_forecast = [float(predictions[1])]
            aqi_forecast = [int(predictions[2])]
            forecast_hours = [1]
        else:
            # Multi-step forecast
            pm25_forecast = [max(0, float(p[0])) for p in predictions]
            pm10_forecast = [max(0, float(p[1])) for p in predictions]
            aqi_forecast = [max(0, int(p[2])) for p in predictions]
            forecast_hours = list(range(1, len(predictions) + 1))

        # Calculate confidence intervals (simplified)
        if include_confidence:
            pm25_uncertainty = [f * 0.15 for f in pm25_forecast]  # ±15% uncertainty
            pm10_uncertainty = [f * 0.15 for f in pm10_forecast]

            confidence_intervals = {
                'pm25': (
                    [max(0, f - u) for f, u in zip(pm25_forecast, pm25_uncertainty)],
                    [f + u for f, u in zip(pm25_forecast, pm25_uncertainty)]
                ),
                'pm10': (
                    [max(0, f - u) for f, u in zip(pm10_forecast, pm10_uncertainty)],
                    [f + u for f, u in zip(pm10_forecast, pm10_uncertainty)]
                )
            }
        else:
            confidence_intervals = {}

        # Determine alert level based on maximum predicted AQI
        max_aqi = max(aqi_forecast)
        if max_aqi <= 50:
            alert_level = "GOOD"
        elif max_aqi <= 100:
            alert_level = "MODERATE"
        elif max_aqi <= 200:
            alert_level = "UNHEALTHY"
        elif max_aqi <= 300:
            alert_level = "VERY_UNHEALTHY"
        else:
            alert_level = "HAZARDOUS"

        # Generate recommendations
        recommendations = self.generate_recommendations(max_aqi, pm25_forecast, current_data)

        return ForecastResult(
            forecast_hours=forecast_hours,
            pm25_forecast=pm25_forecast,
            pm10_forecast=pm10_forecast,
            aqi_forecast=aqi_forecast,
            confidence_intervals=confidence_intervals,
            alert_level=alert_level,
            recommendations=recommendations
        )

    def generate_recommendations(self, max_aqi, pm25_forecast, current_data):
        """Generate health and policy recommendations based on forecast"""
        recommendations = []

        # Health recommendations
        if max_aqi > 200:
            recommendations.append("🚨 Health Alert: Avoid outdoor activities, especially for sensitive groups")
            recommendations.append("😷 Wear N95 masks when going outside")
            recommendations.append("🏠 Keep windows closed and use air purifiers")
        elif max_aqi > 100:
            recommendations.append("⚠️ Sensitive groups should limit outdoor exposure")
            recommendations.append("😷 Consider wearing masks during outdoor activities")
        else:
            recommendations.append("✅ Air quality is acceptable for outdoor activities")

        # Policy recommendations
        if max_aqi > 300:
            recommendations.append("🚫 Implement emergency measures: Odd-even vehicle restrictions")
            recommendations.append("🏭 Temporarily shut down high-polluting industries")
        elif max_aqi > 200:
            recommendations.append("🚗 Encourage public transportation usage")
            recommendations.append("🏗️ Halt construction activities during peak hours")

        # Trend-based recommendations
        if len(pm25_forecast) > 1:
            trend = pm25_forecast[-1] - pm25_forecast[0]
            if trend > 50:
                recommendations.append("📈 Pollution levels are rapidly increasing - take preventive action")
            elif trend < -50:
                recommendations.append("📉 Pollution levels are improving - good time for outdoor activities")

        return recommendations

    def evaluate_model(self, X_val, y_val):
        """Evaluate model performance on validation data"""
        print("📈 Evaluating model performance...")

        # Make predictions on validation set
        y_pred = self.model.predict(X_val, verbose=0)

        # Calculate metrics
        mse = mean_squared_error(y_val, y_pred)
        mae = mean_absolute_error(y_val, y_pred)
        rmse = np.sqrt(mse)

        try:
            r2 = r2_score(y_val, y_pred)
        except:
            r2 = 0.0

        print(f"📊 Validation Metrics:")
        print(f"   MSE: {mse:.4f}")
        print(f"   RMSE: {rmse:.4f}")
        print(f"   MAE: {mae:.4f}")
        print(f"   R²: {r2:.4f}")

    def plot_training_history(self, history):
        """Plot training history"""
        plt.figure(figsize=(15, 5))

        # Loss plot
        plt.subplot(1, 3, 1)
        plt.plot(history.history['loss'], label='Training Loss', alpha=0.8)
        plt.plot(history.history['val_loss'], label='Validation Loss', alpha=0.8)
        plt.title('Model Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # MAE plot
        plt.subplot(1, 3, 2)
        plt.plot(history.history['mae'], label='Training MAE', alpha=0.8)
        plt.plot(history.history['val_mae'], label='Validation MAE', alpha=0.8)
        plt.title('Mean Absolute Error')
        plt.xlabel('Epoch')
        plt.ylabel('MAE')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # MSE plot
        plt.subplot(1, 3, 3)
        plt.plot(history.history['mse'], label='Training MSE', alpha=0.8)
        plt.plot(history.history['val_mse'], label='Validation MSE', alpha=0.8)
        plt.title('Mean Squared Error')
        plt.xlabel('Epoch')
        plt.ylabel('MSE')
        plt.legend()
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.show()

    def plot_forecast(self, forecast_result, show_confidence=True):
        """Plot forecast results"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))

        # PM2.5 forecast
        axes[0, 0].plot(forecast_result.forecast_hours, forecast_result.pm25_forecast,
                       'b-', linewidth=2, label='PM2.5 Forecast')
        if show_confidence and 'pm25' in forecast_result.confidence_intervals:
            lower, upper = forecast_result.confidence_intervals['pm25']
            axes[0, 0].fill_between(forecast_result.forecast_hours, lower, upper,
                                  alpha=0.3, color='blue', label='Confidence Interval')
        axes[0, 0].set_title('PM2.5 Forecast')
        axes[0, 0].set_xlabel('Hours Ahead')
        axes[0, 0].set_ylabel('PM2.5 (μg/m³)')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)

        # PM10 forecast
        axes[0, 1].plot(forecast_result.forecast_hours, forecast_result.pm10_forecast,
                       'g-', linewidth=2, label='PM10 Forecast')
        if show_confidence and 'pm10' in forecast_result.confidence_intervals:
            lower, upper = forecast_result.confidence_intervals['pm10']
            axes[0, 1].fill_between(forecast_result.forecast_hours, lower, upper,
                                  alpha=0.3, color='green', label='Confidence Interval')
        axes[0, 1].set_title('PM10 Forecast')
        axes[0, 1].set_xlabel('Hours Ahead')
        axes[0, 1].set_ylabel('PM10 (μg/m³)')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)

        # AQI forecast with color coding
        aqi_colors = []
        for aqi in forecast_result.aqi_forecast:
            if aqi <= 50:
                aqi_colors.append('green')
            elif aqi <= 100:
                aqi_colors.append('yellow')
            elif aqi <= 200:
                aqi_colors.append('orange')
            elif aqi <= 300:
                aqi_colors.append('red')
            else:
                aqi_colors.append('maroon')

        axes[1, 0].bar(forecast_result.forecast_hours, forecast_result.aqi_forecast,
                      color=aqi_colors, alpha=0.7)
        axes[1, 0].set_title('AQI Forecast')
        axes[1, 0].set_xlabel('Hours Ahead')
        axes[1, 0].set_ylabel('AQI')
        axes[1, 0].grid(True, alpha=0.3)

        # Alert level summary
        axes[1, 1].text(0.1, 0.8, f"Alert Level: {forecast_result.alert_level}",
                       fontsize=16, fontweight='bold', transform=axes[1, 1].transAxes)
        axes[1, 1].text(0.1, 0.6, f"Max AQI: {max(forecast_result.aqi_forecast)}",
                       fontsize=14, transform=axes[1, 1].transAxes)
        axes[1, 1].text(0.1, 0.4, f"Max PM2.5: {max(forecast_result.pm25_forecast):.1f} μg/m³",
                       fontsize=14, transform=axes[1, 1].transAxes)

        # Recommendations
        rec_text = "\n".join(forecast_result.recommendations[:3])  # Show first 3 recommendations
        axes[1, 1].text(0.1, 0.2, "Key Recommendations:", fontweight='bold',
                       fontsize=12, transform=axes[1, 1].transAxes)
        axes[1, 1].text(0.1, 0.05, rec_text, fontsize=10,
                       transform=axes[1, 1].transAxes, wrap=True)
        axes[1, 1].set_xlim(0, 1)
        axes[1, 1].set_ylim(0, 1)
        axes[1, 1].axis('off')

        plt.tight_layout()
        plt.show()

    def save_model(self, filepath_base="delhi_pollution_forecaster"):
        """Save the trained model and preprocessing objects"""
        if not self.is_trained:
            print("⚠️ No trained model to save!")
            return

        # Save model
        self.model.save(f"{filepath_base}_model.keras")

        # Save scalers
        joblib.dump(self.scaler_features, f"{filepath_base}_scaler_features.pkl")
        joblib.dump(self.scaler_target, f"{filepath_base}_scaler_target.pkl")

        # Save configuration
        config = {
            'sequence_length': self.sequence_length,
            'forecast_horizon': self.forecast_horizon,
            'feature_columns': self.feature_columns,
            'target_columns': self.target_columns,
            'delhi_lat': self.delhi_lat,
            'delhi_lon': self.delhi_lon
        }
        joblib.dump(config, f"{filepath_base}_config.pkl")

        print(f"✅ Model saved successfully as {filepath_base}_*")

    def load_model(self, filepath_base="delhi_pollution_forecaster"):
        """Load a previously trained model"""
        try:
            # Load model
            self.model = load_model(f"{filepath_base}_model.keras")

            # Load scalers
            self.scaler_features = joblib.load(f"{filepath_base}_scaler_features.pkl")
            self.scaler_target = joblib.load(f"{filepath_base}_scaler_target.pkl")

            # Load configuration
            config = joblib.load(f"{filepath_base}_config.pkl")
            self.sequence_length = config['sequence_length']
            self.forecast_horizon = config['forecast_horizon']
            self.feature_columns = config['feature_columns']
            self.target_columns = config['target_columns']
            self.delhi_lat = config.get('delhi_lat', 28.6475)
            self.delhi_lon = config.get('delhi_lon', 77.3000)

            self.is_trained = True
            print(f"✅ Model loaded successfully from {filepath_base}_*")

        except Exception as e:
            print(f"❌ Error loading model: {e}")

    def batch_forecast(self, data, n_forecasts=7):
        """Generate multiple sequential forecasts"""
        print(f"🔄 Generating {n_forecasts} sequential forecasts...")

        forecasts = []
        current_data = data.copy()

        for i in range(n_forecasts):
            # Make forecast
            forecast = self.forecast_pollution(current_data.tail(self.sequence_length))
            forecasts.append(forecast)

            # Simulate data progression (simplified)
            # In real implementation, you'd use actual new measurements
            next_hour_data = current_data.iloc[-1].copy()
            next_hour_data['timestamp'] = next_hour_data['timestamp'] + timedelta(hours=1)
            next_hour_data['pm25'] = forecast.pm25_forecast[0] if forecast.pm25_forecast else next_hour_data['pm25']
            next_hour_data['pm10'] = forecast.pm10_forecast[0] if forecast.pm10_forecast else next_hour_data['pm10']
            next_hour_data['aqi'] = forecast.aqi_forecast[0] if forecast.aqi_forecast else next_hour_data['aqi']

            # Add small random variations to other features
            for col in ['temperature', 'humidity', 'wind_speed', 'pressure']:
                if col in next_hour_data:
                    next_hour_data[col] += np.random.normal(0, 0.1 * next_hour_data[col])

            # Append new data point
            current_data = pd.concat([current_data, next_hour_data.to_frame().T], ignore_index=True)

        return forecasts

def main():
    """Main function demonstrating the pollution forecasting system"""

    print("🌏 Delhi Pollution Forecasting System")
    print("=" * 50)

    # Initialize forecaster
    print("🤖 Initializing LSTM forecaster...")
    forecaster = DelhiPollutionForecaster(
        sequence_length=72,    # Use 3 days of history
        forecast_horizon=24    # Predict 24 hours ahead
    )

    # Option 1: Train with synthetic data
    print("\n📊 Training model with synthetic data...")
    history = forecaster.train(
        data=None,  # Will generate synthetic data
        validation_split=0.2,
        epochs=50,  # Reduced for demo - use 100+ for production
        batch_size=64
    )

    # Option 2: Load pre-trained model (uncomment to use)
    # print("\n📂 Loading pre-trained model...")
    # forecaster.load_model("delhi_pollution_forecaster")

    # Generate current conditions for forecasting
    print("\n🔮 Generating pollution forecast...")
    sample_data = forecaster.generate_synthetic_dataset(n_days=4)

    # Make forecast
    forecast_result = forecaster.forecast_pollution(
        current_data=sample_data.tail(forecaster.sequence_length),
        include_confidence=True
    )

    # Display results
    print("\n" + "=" * 60)
    print("🌆 DELHI POLLUTION FORECAST RESULTS")
    print("=" * 60)

    print(f"🚨 Alert Level: {forecast_result.alert_level}")
    print(f"⏰ Forecast Period: Next {len(forecast_result.forecast_hours)} hours")

    print(f"\n📊 Pollution Forecast:")
    for i, (hour, pm25, pm10, aqi) in enumerate(zip(
        forecast_result.forecast_hours,
        forecast_result.pm25_forecast,
        forecast_result.pm10_forecast,
        forecast_result.aqi_forecast
    )):
        status = "🟢" if aqi <= 50 else "🟡" if aqi <= 100 else "🟠" if aqi <= 200 else "🔴"
        print(f"   {hour:2d}h: PM2.5={pm25:6.1f} μg/m³, PM10={pm10:6.1f} μg/m³, AQI={aqi:3d} {status}")

    print(f"\n💡 Recommendations:")
    for i, rec in enumerate(forecast_result.recommendations, 1):
        print(f"   {i}. {rec}")

    # Plot forecast
    print("\n📈 Generating forecast visualization...")
    forecaster.plot_forecast(forecast_result, show_confidence=True)

    # Save model for future use
    print("\n💾 Saving trained model...")
    forecaster.save_model("delhi_pollution_forecaster")

    # Demonstrate batch forecasting
    print("\n🔄 Demonstrating batch forecasting...")
    batch_forecasts = forecaster.batch_forecast(sample_data, n_forecasts=3)

    print(f"📊 Generated {len(batch_forecasts)} sequential forecasts")
    for i, forecast in enumerate(batch_forecasts, 1):
        max_aqi = max(forecast.aqi_forecast)
        print(f"   Forecast {i}: Max AQI = {max_aqi} ({forecast.alert_level})")

    print("\n🎉 Forecasting system demonstration completed!")
    print("\n📋 Next Steps for Production:")
    print("• Replace synthetic data with real historical pollution/weather data")
    print("• Implement real-time data ingestion pipeline")
    print("• Set up automated model retraining with fresh data")
    print("• Deploy API for real-time forecast serving")
    print("• Add ensemble methods for improved accuracy")
    print("• Integrate with alerting systems for health advisories")

# Additional utility functions
def create_forecast_report(forecast_result, location="Delhi"):
    """Generate a formatted forecast report"""
    report = f"""

🌆 {location.upper()} AIR QUALITY FORECAST REPORT
{'=' * 50}
📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🚨 Alert Level: {forecast_result.alert_level}
⏰ Forecast Horizon: {max(forecast_result.forecast_hours)} hours

📊 POLLUTION LEVELS FORECAST:
{'-' * 30}
Max PM2.5: {max(forecast_result.pm25_forecast):.1f} μg/m³
Max PM10:  {max(forecast_result.pm10_forecast):.1f} μg/m³
Max AQI:   {max(forecast_result.aqi_forecast)}

💡 HEALTH RECOMMENDATIONS:
{'-' * 30}
"""

    for i, rec in enumerate(forecast_result.recommendations, 1):
        report += f"{i}. {rec}\n"

    return report

def analyze_forecast_trends(forecast_result):
    """Analyze trends in the forecast"""
    pm25_trend = forecast_result.pm25_forecast[-1] - forecast_result.pm25_forecast[0]
    aqi_trend = forecast_result.aqi_forecast[-1] - forecast_result.aqi_forecast[0]

    trends = {
        'pm25_change': pm25_trend,
        'aqi_change': aqi_trend,
        'improving': pm25_trend < -20,
        'deteriorating': pm25_trend > 20,
        'stable': abs(pm25_trend) <= 20
    }

    return trends

if __name__ == "__main__":
    main()