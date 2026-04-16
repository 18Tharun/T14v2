"""
Prediction Agent for Hackathon AI Solutions

Provides forecasting, analytics, and predictive capabilities
that can be configured for different problem statements.
"""

from typing import Any, Dict, List, Optional
import json
from datetime import datetime, timedelta
import numpy as np

from app.ai.solution_registry import AISolution, SolutionConfig, SolutionType, register_solution

@register_solution
class PredictionAgent(AISolution):
    """AI-powered prediction and forecasting agent"""
    
    def get_solution_info(self) -> SolutionConfig:
        return SolutionConfig(
            solution_type=SolutionType.PREDICTION,
            name="prediction_agent",
            description="AI-powered prediction and forecasting for various domains",
            version="1.0.0",
            required_params=["prediction_type", "time_horizon"],
            optional_params={
                "confidence_threshold": 0.8,
                "model_type": "ensemble",
                "feature_importance": True,
                "explanation_level": "detailed"
            },
            input_schema={
                "type": "object",
                "properties": {
                    "historical_data": {"type": "array", "description": "Historical time series data"},
                    "features": {"type": "object", "description": "Additional features for prediction"},
                    "target_variable": {"type": "string", "description": "Variable to predict"},
                    "context": {"type": "object", "description": "Domain-specific context"}
                },
                "required": ["historical_data", "target_variable"]
            },
            output_schema={
                "type": "object",
                "properties": {
                    "predictions": {"type": "array", "description": "Predicted values"},
                    "confidence_scores": {"type": "array", "description": "Confidence for each prediction"},
                    "feature_importance": {"type": "object", "description": "Important features"},
                    "explanation": {"type": "string", "description": "Human-readable explanation"},
                    "recommendations": {"type": "array", "description": "Actionable recommendations"}
                }
            }
        )
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data"""
        required_fields = ["historical_data", "target_variable"]
        
        for field in required_fields:
            if field not in input_data:
                raise ValueError(f"Missing required field: {field}")
        
        if not isinstance(input_data["historical_data"], list) or len(input_data["historical_data"]) < 3:
            raise ValueError("historical_data must be a list with at least 3 data points")
        
        return True
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process prediction request"""
        self.validate_input(input_data)
        
        prediction_type = self.config.get("prediction_type", "time_series")
        time_horizon = self.config.get("time_horizon", 5)
        confidence_threshold = self.config.get("confidence_threshold", 0.8)
        
        if prediction_type == "time_series":
            return self._time_series_prediction(input_data, time_horizon, confidence_threshold)
        elif prediction_type == "classification":
            return self._classification_prediction(input_data, confidence_threshold)
        elif prediction_type == "anomaly_detection":
            return self._anomaly_prediction(input_data, confidence_threshold)
        else:
            raise ValueError(f"Unsupported prediction type: {prediction_type}")
    
    def _time_series_prediction(self, input_data: Dict[str, Any], time_horizon: int, confidence_threshold: float) -> Dict[str, Any]:
        """Time series forecasting"""
        historical_data = input_data["historical_data"]
        
        # Simple moving average prediction (placeholder for sophisticated models)
        recent_values = historical_data[-min(10, len(historical_data)):]
        trend = np.mean(np.diff(recent_values)) if len(recent_values) > 1 else 0
        
        predictions = []
        confidence_scores = []
        
        last_value = historical_data[-1]
        for i in range(time_horizon):
            # Predict next value with trend
            next_value = last_value + trend + np.random.normal(0, 0.1)
            predictions.append(float(next_value))
            
            # Calculate confidence (decreases with time horizon)
            confidence = max(0.5, confidence_threshold - (i * 0.1))
            confidence_scores.append(confidence)
            
            last_value = next_value
        
        # Feature importance analysis
        feature_importance = {
            "trend": 0.4,
            "recent_values": 0.3,
            "volatility": 0.2,
            "seasonality": 0.1
        }
        
        explanation = f"Based on the recent trend of {trend:.2f}, the system predicts {'an increase' if trend > 0 else 'a decrease'} over the next {time_horizon} periods. Confidence decreases with longer time horizons."
        
        recommendations = self._generate_time_series_recommendations(trend, predictions, historical_data)
        
        return {
            "predictions": predictions,
            "confidence_scores": confidence_scores,
            "feature_importance": feature_importance,
            "explanation": explanation,
            "recommendations": recommendations
        }
    
    def _classification_prediction(self, input_data: Dict[str, Any], confidence_threshold: float) -> Dict[str, Any]:
        """Classification prediction"""
        features = input_data.get("features", {})
        context = input_data.get("context", {})
        
        # Simulate classification logic
        risk_factors = {
            "high_risk_indicators": [],
            "medium_risk_indicators": [],
            "low_risk_indicators": []
        }
        
        # Analyze features for risk assessment
        for feature, value in features.items():
            if isinstance(value, (int, float)):
                if value > 0.8:
                    risk_factors["high_risk_indicators"].append(feature)
                elif value > 0.5:
                    risk_factors["medium_risk_indicators"].append(feature)
                else:
                    risk_factors["low_risk_indicators"].append(feature)
        
        # Calculate overall risk score
        high_risk_count = len(risk_factors["high_risk_indicators"])
        medium_risk_count = len(risk_factors["medium_risk_indicators"])
        
        if high_risk_count >= 2:
            prediction = "high_risk"
            confidence = 0.9
        elif high_risk_count >= 1 or medium_risk_count >= 3:
            prediction = "medium_risk"
            confidence = 0.7
        else:
            prediction = "low_risk"
            confidence = 0.8
        
        explanation = f"Classification based on {high_risk_count} high-risk and {medium_risk_count} medium-risk indicators. Overall assessment: {prediction.replace('_', ' ').title()}."
        
        recommendations = [
            f"Monitor {high_risk_count} high-risk indicators closely" if high_risk_count > 0 else "No immediate high-risk concerns",
            f"Review {medium_risk_count} medium-risk factors" if medium_risk_count > 0 else "Low risk profile detected"
        ]
        
        return {
            "predictions": [prediction],
            "confidence_scores": [confidence],
            "feature_importance": risk_factors,
            "explanation": explanation,
            "recommendations": recommendations
        }
    
    def _anomaly_prediction(self, input_data: Dict[str, Any], confidence_threshold: float) -> Dict[str, Any]:
        """Anomaly detection prediction"""
        historical_data = input_data["historical_data"]
        
        # Calculate statistical parameters
        mean_val = np.mean(historical_data)
        std_val = np.std(historical_data)
        
        # Detect anomalies (values beyond 2 standard deviations)
        anomalies = []
        for i, value in enumerate(historical_data):
            z_score = abs(value - mean_val) / std_val if std_val > 0 else 0
            if z_score > 2:
                anomalies.append({
                    "index": i,
                    "value": value,
                    "z_score": z_score,
                    "severity": "high" if z_score > 3 else "medium"
                })
        
        # Predict future anomaly probability
        recent_volatility = np.std(historical_data[-5:]) if len(historical_data) >= 5 else std_val
        anomaly_probability = min(0.9, recent_volatility / (std_val + 0.001))
        
        explanation = f"Found {len(anomalies)} anomalies in historical data. Current volatility suggests {anomaly_probability:.1%} probability of future anomalies."
        
        recommendations = [
            "Investigate detected anomalies for root causes" if anomalies else "No significant anomalies detected",
            "Implement enhanced monitoring due to elevated volatility" if anomaly_probability > 0.3 else "Continue normal monitoring"
        ]
        
        return {
            "predictions": ["anomaly_detected" if anomalies else "normal"],
            "confidence_scores": [1.0 - anomaly_probability],
            "feature_importance": {
                "statistical_deviation": 0.6,
                "volatility": 0.3,
                "trend_changes": 0.1
            },
            "explanation": explanation,
            "recommendations": recommendations,
            "detected_anomalies": anomalies
        }
    
    def _generate_time_series_recommendations(self, trend: float, predictions: List[float], historical_data: List[float]) -> List[str]:
        """Generate recommendations based on time series analysis"""
        recommendations = []
        
        if abs(trend) > 0.1:
            if trend > 0:
                recommendations.append("Consider capacity planning for expected increase")
                recommendations.append("Monitor for potential resource constraints")
            else:
                recommendations.append("Investigate causes of declining trend")
                recommendations.append("Consider optimization opportunities")
        
        if max(predictions) > max(historical_data) * 1.2:
            recommendations.append("Predicted values exceed historical maximum - verify assumptions")
        
        volatility = np.std(historical_data[-10:]) if len(historical_data) >= 10 else 0
        if volatility > np.std(historical_data) * 1.5:
            recommendations.append("Recent volatility increased - enhance monitoring")
        
        return recommendations
