"""
Classification Engine for Hackathon AI Solutions

Provides document classification, sentiment analysis, and categorization
capabilities that can be configured for different problem statements.
"""

from typing import Any, Dict, List, Optional, Tuple
import re
from collections import Counter
import numpy as np

from app.ai.solution_registry import AISolution, SolutionConfig, SolutionType, register_solution

@register_solution
class ClassificationEngine(AISolution):
    """AI-powered classification and categorization engine"""
    
    def get_solution_info(self) -> SolutionConfig:
        return SolutionConfig(
            solution_type=SolutionType.CLASSIFICATION,
            name="classification_engine",
            description="AI-powered classification for documents, text, and structured data",
            version="1.0.0",
            required_params=["classification_type"],
            optional_params={
                "confidence_threshold": 0.7,
                "multi_label": False,
                "include_explanation": True,
                "custom_categories": []
            },
            input_schema={
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to classify"},
                    "metadata": {"type": "object", "description": "Additional metadata for classification"},
                    "context": {"type": "object", "description": "Domain-specific context"}
                },
                "required": ["text"]
            },
            output_schema={
                "type": "object",
                "properties": {
                    "predicted_class": {"type": "string", "description": "Primary predicted class"},
                    "confidence_scores": {"type": "object", "description": "Confidence scores for all classes"},
                    "explanation": {"type": "string", "description": "Classification explanation"},
                    "key_features": {"type": "array", "description": "Features that influenced classification"},
                    "alternative_classes": {"type": "array", "description": "Alternative classifications"}
                }
            }
        )
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data"""
        if "text" not in input_data:
            raise ValueError("Missing required field: text")
        
        if not isinstance(input_data["text"], str) or len(input_data["text"].strip()) < 3:
            raise ValueError("text must be a non-empty string with at least 3 characters")
        
        return True
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process classification request"""
        self.validate_input(input_data)
        
        classification_type = self.config.get("classification_type", "text_classification")
        confidence_threshold = self.config.get("confidence_threshold", 0.7)
        multi_label = self.config.get("multi_label", False)
        
        if classification_type == "text_classification":
            return self._text_classification(input_data, confidence_threshold, multi_label)
        elif classification_type == "sentiment_analysis":
            return self._sentiment_analysis(input_data, confidence_threshold)
        elif classification_type == "document_categorization":
            return self._document_categorization(input_data, confidence_threshold)
        elif classification_type == "risk_classification":
            return self._risk_classification(input_data, confidence_threshold)
        else:
            raise ValueError(f"Unsupported classification type: {classification_type}")
    
    def _text_classification(self, input_data: Dict[str, Any], confidence_threshold: float, multi_label: bool) -> Dict[str, Any]:
        """General text classification"""
        text = input_data["text"].lower()
        metadata = input_data.get("metadata", {})
        
        # Define classification categories
        categories = {
            "technical": ["system", "algorithm", "code", "programming", "software", "hardware", "technology"],
            "business": ["revenue", "profit", "market", "customer", "sales", "strategy", "management"],
            "quality": ["defect", "quality", "standard", "compliance", "audit", "inspection", "procedure"],
            "operations": ["production", "manufacturing", "process", "efficiency", "workflow", "operations"],
            "safety": ["safety", "risk", "hazard", "incident", "accident", "protocol", "security"]
        }
        
        # Calculate category scores
        category_scores = {}
        for category, keywords in categories.items():
            score = 0
            for keyword in keywords:
                score += text.count(keyword) * 0.1
            category_scores[category] = min(score, 1.0)
        
        # Determine primary class
        if multi_label:
            predicted_classes = [cat for cat, score in category_scores.items() if score >= confidence_threshold]
            primary_class = predicted_classes[0] if predicted_classes else "unknown"
        else:
            primary_class = max(category_scores, key=category_scores.get)
        
        # Generate explanation
        top_keywords = self._extract_top_keywords(text, categories[primary_class])
        explanation = f"Classified as '{primary_class}' based on keywords: {', '.join(top_keywords)}"
        
        # Get alternative classes
        sorted_scores = sorted(category_scores.items(), key=lambda x: x[1], reverse=True)
        alternative_classes = [cat for cat, score in sorted_scores[1:4] if score > 0.1]
        
        return {
            "predicted_class": primary_class,
            "confidence_scores": category_scores,
            "explanation": explanation,
            "key_features": top_keywords,
            "alternative_classes": alternative_classes
        }
    
    def _sentiment_analysis(self, input_data: Dict[str, Any], confidence_threshold: float) -> Dict[str, Any]:
        """Sentiment analysis classification"""
        text = input_data["text"].lower()
        
        # Sentiment keywords
        positive_words = ["good", "excellent", "improved", "success", "effective", "optimal", "satisfied", "approved"]
        negative_words = ["bad", "poor", "failed", "problem", "issue", "defect", "rejected", "inadequate"]
        neutral_words = ["report", "data", "analysis", "review", "assessment", "evaluation"]
        
        # Calculate sentiment scores
        positive_score = sum(text.count(word) for word in positive_words) * 0.1
        negative_score = sum(text.count(word) for word in negative_words) * 0.1
        neutral_score = sum(text.count(word) for word in neutral_words) * 0.1
        
        # Normalize scores
        total_score = positive_score + negative_score + neutral_score
        if total_score > 0:
            positive_score /= total_score
            negative_score /= total_score
            neutral_score /= total_score
        
        sentiment_scores = {
            "positive": positive_score,
            "negative": negative_score,
            "neutral": neutral_score
        }
        
        # Determine primary sentiment
        predicted_sentiment = max(sentiment_scores, key=sentiment_scores.get)
        confidence = sentiment_scores[predicted_sentiment]
        
        # Generate explanation
        if predicted_sentiment == "positive":
            explanation = "Text expresses positive sentiment with optimistic language"
        elif predicted_sentiment == "negative":
            explanation = "Text expresses negative sentiment with concern or criticism"
        else:
            explanation = "Text appears neutral and factual"
        
        return {
            "predicted_class": predicted_sentiment,
            "confidence_scores": sentiment_scores,
            "explanation": explanation,
            "key_features": self._extract_sentiment_features(text),
            "alternative_classes": [sent for sent, score in sorted(sentiment_scores.items(), key=lambda x: x[1], reverse=True)[1:3]]
        }
    
    def _document_categorization(self, input_data: Dict[str, Any], confidence_threshold: float) -> Dict[str, Any]:
        """Document categorization"""
        text = input_data["text"].lower()
        metadata = input_data.get("metadata", {})
        
        # Document types
        document_types = {
            "sop": ["standard", "procedure", "protocol", "guideline", "instruction", "step"],
            "report": ["report", "analysis", "summary", "findings", "results", "conclusion"],
            "compliance": ["compliance", "regulation", "audit", "certification", "standard", "requirement"],
            "incident": ["incident", "accident", "failure", "breakdown", "issue", "problem"],
            "request": ["request", "application", "petition", "submission", "proposal", "recommendation"]
        }
        
        # Calculate document type scores
        type_scores = {}
        for doc_type, keywords in document_types.items():
            score = 0
            for keyword in keywords:
                score += text.count(keyword) * 0.15
            type_scores[doc_type] = min(score, 1.0)
        
        # Consider metadata hints
        if "filename" in metadata:
            filename = metadata["filename"].lower()
            if "sop" in filename:
                type_scores["sop"] += 0.3
            elif "report" in filename:
                type_scores["report"] += 0.3
        
        # Determine primary type
        predicted_type = max(type_scores, key=type_scores.get)
        
        explanation = f"Document categorized as '{predicted_type}' based on content and structure analysis"
        
        return {
            "predicted_class": predicted_type,
            "confidence_scores": type_scores,
            "explanation": explanation,
            "key_features": self._extract_document_features(text, predicted_type),
            "alternative_classes": [doc_type for doc_type, score in sorted(type_scores.items(), key=lambda x: x[1], reverse=True)[1:3]]
        }
    
    def _risk_classification(self, input_data: Dict[str, Any], confidence_threshold: float) -> Dict[str, Any]:
        """Risk level classification"""
        text = input_data["text"].lower()
        metadata = input_data.get("metadata", {})
        
        # Risk indicators
        high_risk_words = ["critical", "urgent", "severe", "danger", "failure", "shutdown", "emergency"]
        medium_risk_words = ["moderate", "concern", "issue", "problem", "deviation", "non-compliance"]
        low_risk_words = ["minor", "observation", "suggestion", "improvement", "recommendation"]
        
        # Calculate risk scores
        high_score = sum(text.count(word) for word in high_risk_words) * 0.2
        medium_score = sum(text.count(word) for word in medium_risk_words) * 0.15
        low_score = sum(text.count(word) for word in low_risk_words) * 0.1
        
        # Normalize scores
        total_score = high_score + medium_score + low_score
        if total_score > 0:
            high_score /= total_score
            medium_score /= total_score
            low_score /= total_score
        
        risk_scores = {
            "high_risk": high_score,
            "medium_risk": medium_score,
            "low_risk": low_score
        }
        
        # Determine risk level
        predicted_risk = max(risk_scores, key=risk_scores.get)
        confidence = risk_scores[predicted_risk]
        
        # Generate explanation
        if predicted_risk == "high_risk":
            explanation = "High risk classification due to critical indicators and urgency language"
        elif predicted_risk == "medium_risk":
            explanation = "Medium risk classification with moderate concern indicators"
        else:
            explanation = "Low risk classification with minor observations"
        
        return {
            "predicted_class": predicted_risk,
            "confidence_scores": risk_scores,
            "explanation": explanation,
            "key_features": self._extract_risk_features(text),
            "alternative_classes": [risk for risk, score in sorted(risk_scores.items(), key=lambda x: x[1], reverse=True)[1:3]]
        }
    
    def _extract_top_keywords(self, text: str, category_keywords: List[str]) -> List[str]:
        """Extract top matching keywords from text"""
        found_keywords = []
        for keyword in category_keywords:
            if keyword in text:
                found_keywords.append(keyword)
        return found_keywords[:5]  # Return top 5
    
    def _extract_sentiment_features(self, text: str) -> List[str]:
        """Extract sentiment-related features"""
        features = []
        if any(word in text for word in ["excellent", "outstanding", "perfect"]):
            features.append("strong_positive_language")
        if any(word in text for word in ["terrible", "awful", "disaster"]):
            features.append("strong_negative_language")
        if "?" in text:
            features.append("question_format")
        if "!" in text:
            features.append("exclamatory_tone")
        return features
    
    def _extract_document_features(self, text: str, doc_type: str) -> List[str]:
        """Extract document-specific features"""
        features = []
        if len(text.split()) > 500:
            features.append("long_document")
        elif len(text.split()) < 100:
            features.append("short_document")
        
        if "step 1" in text or "procedure" in text:
            features.append("procedural_content")
        if "conclusion" in text or "summary" in text:
            features.append("summary_section")
        if "data" in text or "analysis" in text:
            features.append("analytical_content")
        
        return features
    
    def _extract_risk_features(self, text: str) -> List[str]:
        """Extract risk-related features"""
        features = []
        if "urgent" in text or "immediate" in text:
            features.append("time_sensitivity")
        if "safety" in text or "hazard" in text:
            features.append("safety_concerns")
        if "compliance" in text or "regulation" in text:
            features.append("regulatory_impact")
        if "financial" in text or "cost" in text:
            features.append("financial_impact")
        
        return features
