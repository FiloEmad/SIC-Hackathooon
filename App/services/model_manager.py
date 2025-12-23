import random
import time

class ModelManager:
    def __init__(self):
        # List of available models
        self.models = ['ADHD', 'Epilepsy', 'Autism', 'Schizophrenia']

    def analyze_signal(self, file_path):
        """
        Simulates running the signal through multiple models.
        In a real scenario, this would load .h5 or .pkl models and predict.
        """
        results = {}
        
        # Simulate processing time
        time.sleep(1.5) 

        # Mock logic: Generate random confidence scores
        # Can use file_path context to skew results if needed for testing
        
        for model_name in self.models:
            # Random probability between 0 and 1
            probability = random.uniform(0.1, 0.95)
            
            # Simple threshold logic for "Positive" vs "Negative"
            prediction = "Positive" if probability > 0.6 else "Negative"
            
            results[model_name] = {
                "prediction": prediction,
                "confidence": round(probability * 100, 2)
            }
            
        return results

model_manager = ModelManager()
