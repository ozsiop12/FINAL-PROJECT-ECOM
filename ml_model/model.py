from typing import Dict, Any, Optional
import os
import joblib
import numpy as np


class SpendingPredictor:
    
    def __init__(self, model_path: str = "ml_model/saved_models/spending_predictor.pkl"):
        self.model = None
        self.scaler = None
        self.model_path = model_path
        self.feature_names = None
        self.metrics = None
        
        if self.is_model_available():
            self.load_model()
    
    def is_model_available(self) -> bool:
        return os.path.exists(self.model_path)
    
    def load_model(self):
        if not self.is_model_available():
            raise FileNotFoundError(f"Model not found at {self.model_path}")
        
        model_data = joblib.load(self.model_path)
        self.model = model_data['model']
        self.scaler = model_data.get('scaler')
        self.feature_names = model_data.get('feature_names', [])
        raw_metrics = model_data.get('metrics', {})
        self.metrics = {
            key: float(value) if hasattr(value, "item") else value
            for key, value in raw_metrics.items()
        }
        
        print(f"Model loaded - R²: {self.metrics.get('test_r2', 0):.4f}")
    
    def prepare_features(self, features: Dict[str, Any]) -> np.ndarray:
        expected_features = [
            'transaction_count',
            'total_items',
            'avg_transaction_value',
            'std_transaction_value',
            'customer_lifetime_days',
            'avg_items_per_transaction'
        ]
        
        feature_values = []
        for feature_name in expected_features:
            if feature_name not in features:
                raise ValueError(f"Missing feature: {feature_name}")
            feature_values.append(features[feature_name])
        
        return np.array([feature_values])
    
    def predict(self, features: Dict[str, Any]) -> Optional[float]:
        if self.model is None:
            return None
        
        feature_array = self.prepare_features(features)
        
        if self.scaler is not None:
            feature_array = self.scaler.transform(feature_array)
        
        prediction = self.model.predict(feature_array)[0]
        return max(0, float(prediction))
    
    def get_model_info(self) -> Dict[str, Any]:
        if self.model is None:
            return {"status": "No model loaded"}
        
        return {
            "status": "Model loaded",
            "feature_names": self.feature_names,
            "metrics": self.metrics,
            "model_type": "Linear Regression"
        }


UserBehaviorPredictor = SpendingPredictor


