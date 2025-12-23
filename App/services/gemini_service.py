import google.generativeai as genai
import os
import markdown

class GeminiService:
    def __init__(self):
        api_key = os.environ.get('GEMINI_API_KEY')
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-3-flash-preview')
        else:
            self.model = None
            print("Warning: GEMINI_API_KEY not found.")

    def generate_report(self, patient, medical_history, analysis_results):
        if not self.model:
            return "Gemini API Key missing. Cannot generate report."

        # Construct the prompt
        prompt = f"""
        You are an expert Neurologist and Psychiatrist AI assistant. 
        Your task is to generate a comprehensive medical report for a doctor based on the following patient data and EEG analysis results from multiple AI models.

        **Patient Information:**
        - Name: {patient.name}
        - Age: {patient.age}
        - Gender: {patient.gender}
        
        **Medical History:**
        - Conditions: {medical_history.conditions if medical_history else 'None'}
        - Medications: {medical_history.medications if medical_history else 'None'}
        - Allergies: {medical_history.allergies if medical_history else 'None'}
        - Notes: {medical_history.notes if medical_history else 'None'}

        **EEG Analysis Results (AI Models):**
        {self._format_results(analysis_results)}

        **Instructions:**
        1. Analyze the AI model results. Note that these are probabilistic models.
        2. Correlate findings with the patient's history if relevant.
        3. Provide a structured report with:
            - **Summary of Findings**: Brief overview.
            - **Model Interpretations**: Discuss the likelihood of each condition (ADHD, Epilepsy, Autism, Schizophrenia) based on the confidence scores.
            - **Clinical Recommendation**: Suggest next steps for the doctor (e.g., further specific tests, clinical interview focus).
            - **Disclaimer**: State that this is an AI-generated aid and not a final diagnosis.
        
        Format the output in clean Markdown.
        """
        
        try:
            response = self.model.generate_content(prompt)
            raw_report = response.text.strip()
            html_report = markdown.markdown(raw_report)
            return html_report
        except Exception as e:
            return f"Error generating report: {str(e)}"

    def _format_results(self, results):
        formatted = ""
        for model_name, data in results.items():
            formatted += f"- **{model_name}**: {data['prediction']} (Confidence: {data['confidence']}%)\n"
        return formatted

gemini_service = GeminiService()
