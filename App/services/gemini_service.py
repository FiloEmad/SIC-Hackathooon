import google.generativeai as genai
import os
import markdown

class GeminiService:
    def __init__(self):
        api_key = os.environ.get('GEMINI_API_KEY')
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            self.model = None
            print("Warning: GEMINI_API_KEY not found.")

    def generate_report(self, patient, medical_history, analysis_results):
        if not self.model:
            return "Gemini API Key missing. Cannot generate report."

 # Construct the medical-grade prompt
        prompt = f"""
        # ROLE
        You are acting as a Senior Consultant in Neuropsychiatry. Your goal is to synthesize 
        complex AI-driven EEG data into a structured clinical consultation report for a referring physician.

        # PATIENT PROFILE
        - **Name:** {patient.name}
        - **Age/Gender:** {patient.age} / {patient.gender}
        - **Significant History:** {medical_history.conditions if medical_history else 'None'}
        - **Current Pharmacotherapy:** {medical_history.medications if medical_history else 'None'}
        - **Known Allergies:** {medical_history.allergies if medical_history else 'None'}

        # DATA SOURCE: MULTI-MODAL EEG AI ANALYSIS
        {self._format_results(analysis_results)}

        # REPORTING REQUIREMENTS
        Please provide the report in a formal medical format using the following sections:

        1. **CLINICAL SUMMARY**: A 2-3 sentence high-level overview of the patient's neurological state as suggested by the EEG data.
        
        2. **DIAGNOSTIC INDICATORS (AI Interpretation)**:
           - Analyze the probability and confidence of: ADHD, Seizure Activity (Epilepsy), and Schizophrenia.
           - Classify findings as 'Insignificant', 'Borderline', or 'Highly Suggestive' based on confidence intervals.
           - Mention if the AI results conflict with each other or with the patient's known history.

        3. **NEURO-PSYCH CORRELATION**: 
           - Explain how the AI findings relate to the patient's known conditions (e.g., "The high seizure probability is consistent with the patient's history of {medical_history.conditions}").
           - If no history exists, discuss potential clinical manifestations of the high-probability markers found.

        4. **SUGGESTED CLINICAL CORRELATION (Next Steps)**:
           - Recommend specific clinical actions (e.g., Sleep-deprived EEG, Neuropsychological testing, MRI, or medication review).
           - Provide focus areas for the next clinical interview.

        5. **LIMITATIONS & MEDICAL DISCLAIMER**:
           - Explicitly state that EEG AI analysis is a screening tool.
           - Emphasize that these findings must be correlated with clinical observation and "Gold Standard" diagnostic criteria (e.g., DSM-5 or ILAE classifications).

        **FORMATTING**: Use clean Markdown with bold headers and bullet points. Maintain a professional, objective, and analytical tone.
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
