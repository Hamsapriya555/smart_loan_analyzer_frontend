import pandas as pd
import numpy as np
import json
from datetime import datetime

def source_attribution_training_example():
    """
    ONE TRAINING SAMPLE for Source Attribution Model

    This represents a winter morning pollution event in Delhi with high stubble burning contribution
    """

    print("🎯 SOURCE ATTRIBUTION MODEL - TRAINING SAMPLE")
    print("=" * 60)

    # Single training record (what the model learns from)
    training_sample = {
        # TIMESTAMP & TEMPORAL FEATURES
        'timestamp': '2024-01-15T08:30:00Z',
        'hour': 8,                    # Morning hour
        'day_of_year': 15,           # Day 15 of year
        'month': 1,                   # January (winter)
        'is_winter': 1,               # Winter season flag
        'is_peak_hour': 1,            # Peak traffic hour

        # AIR QUALITY FEATURES (INPUT)
        'pm25': 285.5,                # Current PM2.5 reading
        'pm25_log': 5.654,            # log(1 + pm25)
        'pm25_squared': 81510.25,     # pm25^2 for non-linear patterns

        # METEOROLOGICAL FEATURES (INPUT)
        'temperature': 8.5,           # Cold winter morning
        'humidity': 78.0,             # High humidity (poor dispersion)
        'wind_speed': 3.2,            # Low wind speed (poor dispersion)
        'wind_direction': 295.0,      # NW wind (from stubble regions)
        'pressure': 1018.5,           # High pressure (stable atmosphere)
        'precipitation': 0.0,         # No rain

        # WIND VECTOR COMPONENTS (DERIVED)
        'wind_u': -1.35,              # U-component of wind
        'wind_v': 2.89,               # V-component of wind

        # FIRE EVENT FEATURES (INPUT)
        'total_fires': 8,             # Number of fire events detected
        'total_radiative_power': 2450.7,  # Total fire power (MW)
        'avg_fire_distance': 185.3,   # Average distance from Delhi (km)
        'fires_in_wind_direction': 6, # Fires aligned with wind direction
        'max_radiative_power': 850.0, # Strongest single fire (MW)
        'weighted_fire_influence': 13.2,  # Distance-weighted fire influence

        # ATMOSPHERIC STABILITY FEATURES (DERIVED)
        'stability_indicator': 2.66,  # temp / (wind_speed + 0.1)
        'pollution_potential': 284.7, # (humidity * pressure) / (temp + 273.15)

        # 🎯 TARGET VARIABLES - GROUND TRUTH SOURCE PERCENTAGES
        # (What we want the model to learn to predict)
        'stubble_burning_pct': 67.2,     # 67.2% from stubble burning
        'vehicular_pct': 18.4,           # 18.4% from vehicles
        'industrial_pct': 9.1,           # 9.1% from industry
        'dust_construction_pct': 3.8,    # 3.8% from dust/construction
        'other_pct': 1.5                 # 1.5% from other sources
    }

    print("📋 TRAINING SAMPLE BREAKDOWN:")
    print()
    print("🕐 TEMPORAL CONTEXT:")
    print(f"   Time: {training_sample['timestamp']} (Winter morning, peak hour)")
    print(f"   Season: {'Winter' if training_sample['is_winter'] else 'Non-winter'}")
    print(f"   Traffic: {'Peak hour' if training_sample['is_peak_hour'] else 'Off-peak'}")

    print("\n🌡️ WEATHER CONDITIONS:")
    print(f"   PM2.5: {training_sample['pm25']} μg/m³ (Very High)")
    print(f"   Temperature: {training_sample['temperature']}°C (Cold)")
    print(f"   Humidity: {training_sample['humidity']}% (High)")
    print(f"   Wind: {training_sample['wind_speed']} kph from {training_sample['wind_direction']}° (Low NW)")
    print(f"   Pressure: {training_sample['pressure']} hPa (Stable)")

    print("\n🔥 FIRE EVENT DATA:")
    print(f"   Total Fires: {training_sample['total_fires']} events")
    print(f"   Fire Power: {training_sample['total_radiative_power']} MW")
    print(f"   Wind-Aligned Fires: {training_sample['fires_in_wind_direction']} events")
    print(f"   Max Fire Power: {training_sample['max_radiative_power']} MW")

    print("\n🎯 GROUND TRUTH LABELS (What model learns):")
    print(f"   🌾 Stubble Burning: {training_sample['stubble_burning_pct']:.1f}%")
    print(f"   🚗 Vehicular: {training_sample['vehicular_pct']:.1f}%")
    print(f"   🏭 Industrial: {training_sample['industrial_pct']:.1f}%")
    print(f"   🏗️ Dust/Construction: {training_sample['dust_construction_pct']:.1f}%")
    print(f"   ❓ Other: {training_sample['other_pct']:.1f}%")
    print(f"   ✅ Total: {sum([training_sample[f'{src}_pct'] for src in ['stubble_burning', 'vehicular', 'industrial', 'dust_construction', 'other']]):.1f}%")

    print("\n🧠 MODEL LEARNING PATTERN:")
    print("   The model learns: When it's winter + NW winds + many fires + high PM2.5")
    print("   → Predict high stubble burning contribution (~67%)")
    print("   This pattern gets reinforced across thousands of similar samples")

    return training_sample

def lstm_forecasting_training_example():
    """
    TIME SERIES SEQUENCE for LSTM Forecasting Model

    Shows 5 consecutive hours (simplified from 72-hour sequences used in training)
    """

    print("\n🔮 LSTM FORECASTING MODEL - TRAINING SEQUENCE")
    print("=" * 60)

    # LSTM needs sequences - here's a simplified 5-hour sequence
    # In reality, we use 72-hour sequences to predict 24 hours ahead

    sequence_data = [
        {
            # HOUR 1: 2024-01-15 04:00 (Early morning accumulation)
            'timestamp': '2024-01-15T04:00:00Z',
            'pm25': 245.3, 'pm10': 387.2, 'aqi': 294,  # TARGET VALUES
            'so2': 18.5, 'no2': 42.1, 'co': 89.2, 'o3': 25.4, 'nh3': 28.7,
            'temperature': 6.2, 'humidity': 85.0, 'wind_speed': 2.1,
            'wind_direction': 285.0, 'pressure': 1019.2, 'precipitation': 0.0,
            'visibility': 1200, 'hour': 4, 'month': 1, 'is_winter': 1,
            'is_weekend': 0, 'is_peak_hour': 0, 'is_night': 1
        },
        {
            # HOUR 2: 2024-01-15 05:00 (Continued accumulation)
            'timestamp': '2024-01-15T05:00:00Z',
            'pm25': 267.8, 'pm10': 423.1, 'aqi': 321,  # TARGET VALUES
            'so2': 19.8, 'no2': 45.3, 'co': 95.7, 'o3': 22.1, 'nh3': 31.2,
            'temperature': 5.8, 'humidity': 87.5, 'wind_speed': 1.9,
            'wind_direction': 288.0, 'pressure': 1019.5, 'precipitation': 0.0,
            'visibility': 980, 'hour': 5, 'month': 1, 'is_winter': 1,
            'is_weekend': 0, 'is_peak_hour': 0, 'is_night': 1
        },
        {
            # HOUR 3: 2024-01-15 06:00 (Pre-dawn peak)
            'timestamp': '2024-01-15T06:00:00Z',
            'pm25': 289.5, 'pm10': 456.8, 'aqi': 347,  # TARGET VALUES
            'so2': 21.2, 'no2': 48.7, 'co': 102.3, 'o3': 19.8, 'nh3': 34.1,
            'temperature': 5.5, 'humidity': 89.0, 'wind_speed': 1.7,
            'wind_direction': 292.0, 'pressure': 1019.8, 'precipitation': 0.0,
            'visibility': 750, 'hour': 6, 'month': 1, 'is_winter': 1,
            'is_weekend': 0, 'is_peak_hour': 0, 'is_night': 1
        },
        {
            # HOUR 4: 2024-01-15 07:00 (Morning traffic starts)
            'timestamp': '2024-01-15T07:00:00Z',
            'pm25': 312.7, 'pm10': 493.2, 'aqi': 375,  # TARGET VALUES
            'so2': 22.8, 'no2': 58.9, 'co': 118.6, 'o3': 17.2, 'nh3': 36.8,
            'temperature': 6.8, 'humidity': 86.2, 'wind_speed': 2.3,
            'wind_direction': 295.0, 'pressure': 1019.1, 'precipitation': 0.0,
            'visibility': 650, 'hour': 7, 'month': 1, 'is_winter': 1,
            'is_weekend': 0, 'is_peak_hour': 1, 'is_night': 0
        },
        {
            # HOUR 5: 2024-01-15 08:00 (Peak traffic hour - what we want to predict)
            'timestamp': '2024-01-15T08:00:00Z',
            'pm25': 335.1, 'pm10': 528.7, 'aqi': 402,  # 🎯 PREDICTION TARGET
            'so2': 24.5, 'no2': 67.3, 'co': 134.8, 'o3': 15.1, 'nh3': 39.7,
            'temperature': 8.1, 'humidity': 83.5, 'wind_speed': 2.8,
            'wind_direction': 298.0, 'pressure': 1018.7, 'precipitation': 0.0,
            'visibility': 580, 'hour': 8, 'month': 1, 'is_winter': 1,
            'is_weekend': 0, 'is_peak_hour': 1, 'is_night': 0
        }
    ]

    print("📊 LSTM TRAINING SEQUENCE (5 hours - simplified from 72h):")
    print()
    print("INPUT SEQUENCE (Hours 1-4) → PREDICT → OUTPUT (Hour 5)")
    print()

    for i, hour_data in enumerate(sequence_data, 1):
        status = "🔴" if hour_data['aqi'] > 300 else "🟠" if hour_data['aqi'] > 200 else "🟡"
        marker = "🎯 TARGET" if i == 5 else f"INPUT {i}"

        print(f"{marker} │ {hour_data['timestamp'][:16]} │ {status}")
        print(f"      │ PM2.5={hour_data['pm25']:5.1f} PM10={hour_data['pm10']:5.1f} AQI={hour_data['aqi']:3d}")
        print(f"      │ T={hour_data['temperature']:4.1f}°C H={hour_data['humidity']:4.1f}% W={hour_data['wind_speed']:4.1f}kph")
        if i < 5:
            print(f"      │ ↓")
        else:
            print(f"      │ ← LSTM predicts this from sequence above")
        print()

    print("🧠 LSTM LEARNING PATTERN:")
    print("   The LSTM learns temporal patterns:")
    print("   • Night accumulation → early morning peak → traffic surge")
    print("   • Temperature inversion effects → wind speed changes")
    print("   • Seasonal patterns → weekly cycles → daily rhythms")
    print("   • Weather-pollution relationships over time")

    print("\n📐 ACTUAL TRAINING DIMENSIONS:")
    print(f"   • Input sequence length: 72 hours (3 days)")
    print(f"   • Features per hour: {len([k for k in sequence_data[0].keys() if k != 'timestamp'])} features")
    print(f"   • Output sequence length: 24 hours (1 day ahead)")
    print(f"   • Targets per hour: 3 (PM2.5, PM10, AQI)")
    print(f"   • Training samples: ~8,000 sequences from 2 years of data")

    return sequence_data

def save_training_examples():
    """Save the training examples in proper formats"""

    print("\n💾 SAVING TRAINING EXAMPLES")
    print("=" * 60)

    # 1. Source Attribution - Single sample format
    source_sample = source_attribution_training_example()

    # Save as DataFrame (how it would appear in CSV)
    source_df = pd.DataFrame([source_sample])
    source_df.to_csv('source_attribution_sample.csv', index=False)
    print(f"✅ Source attribution sample saved: source_attribution_sample.csv")

    # 2. LSTM Forecasting - Time series format
    lstm_sequence = lstm_forecasting_training_example()

    # Save as DataFrame (how it would appear in CSV)
    lstm_df = pd.DataFrame(lstm_sequence)
    lstm_df.to_csv('lstm_forecasting_sequence.csv', index=False)
    print(f"✅ LSTM sequence sample saved: lstm_forecasting_sequence.csv")

    print(f"\n📂 Files created:")
    print(f"   📊 source_attribution_sample.csv - 1 row × {len(source_df.columns)} columns")
    print(f"   📈 lstm_forecasting_sequence.csv - {len(lstm_df)} rows × {len(lstm_df.columns)} columns")

    return source_df, lstm_df

def show_model_usage():
    """Show how these training examples are used"""

    print(f"\n🔧 HOW TRAINING DATA IS USED")
    print("=" * 60)

    print("📊 1. SOURCE ATTRIBUTION MODEL:")
    print("   Input Features (X): pm25, temperature, wind_speed, fires, etc.")
    print("   Target Labels (y): stubble_burning_pct, vehicular_pct, etc.")
    print("   Training: model.fit(X_features, y_percentages)")
    print("   Prediction: percentages = model.predict(new_X_features)")

    print("\n🔮 2. LSTM FORECASTING MODEL:")
    print("   Input Sequences (X): [72 hours × features] shaped array")
    print("   Target Sequences (y): [24 hours × targets] shaped array")
    print("   Training: model.fit(X_sequences, y_sequences)")
    print("   Prediction: future_values = model.predict(current_sequence)")

    print("\n📏 TRAINING DATA SHAPES:")
    print("   Source Model: (n_samples, n_features) → (n_samples, n_sources)")
    print("   LSTM Model: (n_samples, 72, n_features) → (n_samples, 24, 3)")

    print("\n🎯 GROUND TRUTH SOURCES:")
    print("   Source attribution percentages come from:")
    print("   • Expert analysis of pollution episodes")
    print("   • Chemical fingerprinting studies")
    print("   • Emission inventory modeling")
    print("   • Receptor modeling (PMF/CMB)")
    print("   • Domain knowledge + pattern synthesis")

if __name__ == "__main__":
    print("📚 TRAINING DATA EXAMPLES FOR DELHI POLLUTION MODELS")
    print("=" * 70)

    # Generate and save examples
    source_df, lstm_df = save_training_examples()

    # Show usage
    show_model_usage()

    print(f"\n🎉 Training data examples generated successfully!")
    print(f"\n📋 Next steps:")
    print(f"   1. Scale up to thousands/millions of similar samples")
    print(f"   2. Ensure data quality and consistency")
    print(f"   3. Validate ground truth labels with experts")
    print(f"   4. Train models with proper train/validation/test splits")