import os
import joblib
import numpy as np
import mne
from scipy import signal
from scipy.stats import skew, kurtosis
import warnings
import random

# Try importing tensorflow
try:
    from tensorflow.keras.models import load_model, model_from_json
    HAS_TENSORFLOW = True
except ImportError:
    HAS_TENSORFLOW = False
    print("⚠️ TensorFlow not installed. Deep Learning models will not load.")

warnings.filterwarnings('ignore')

# =========================================================
#  CUSTOM CLASS FOR SEIZURE MODEL
# =========================================================
class SeizurePipeline:
    def __init__(self, model=None, preprocessing_params=None):
        self.model = None
        self.preprocessing_params = preprocessing_params
        
        if model:
            self.model_config = model.to_json()
            self.model_weights = model.get_weights()
        else:
            self.model_config = None
            self.model_weights = None

    def _load_model_from_internal_state(self):
        if self.model is None and self.model_config is not None:
            self.model = model_from_json(self.model_config)
            self.model.set_weights(self.model_weights)
            self.model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    def preprocess(self, signal_array):
        mean = self.preprocessing_params['train_mean']
        std = self.preprocessing_params['train_std']
        x = signal_array.T 
        x = x[np.newaxis, ...] 
        x_norm = (x - mean) / std
        return x_norm

    def predict(self, signal_window):
        self._load_model_from_internal_state()
        processed_data = self.preprocess(signal_window)
        prob = self.model.predict(processed_data, verbose=0)[0][0]
        threshold = self.preprocessing_params.get('threshold', 0.5)
        
        # Internal label logic
        label = "Seizure" if prob > threshold else "Normal"
        return label, float(prob)
        
    def __getstate__(self):
        state = self.__dict__.copy()
        state['model'] = None 
        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        self.model = None

# =========================================================
#  MAIN MODEL MANAGER
# =========================================================
class ModelManager:
    def __init__(self):
        self.models_dir = "diganosis_models"
        self.bundles = {}
        self.adhd_assets = {}
        self.seizure_pipeline = None
        
        import __main__
        setattr(__main__, "SeizurePipeline", SeizurePipeline)
        
        # Load Schizophrenia
        try:
            path = os.path.join(self.models_dir, "Shizophrenia", "svm_schizophrenia_model.pkl")
            if os.path.exists(path):
                self.bundles['Schizophrenia'] = joblib.load(path)
        except Exception as e: print(f"⚠️ Schizo Error: {e}")

        if HAS_TENSORFLOW:
            # Load ADHD
            try:
                adhd_dir = os.path.join(self.models_dir, "ADHD")
                m_path = os.path.join(adhd_dir, "adhd_model.pkl")
                if os.path.exists(m_path): self.adhd_assets['model'] = joblib.load(m_path)
                s_path = os.path.join(adhd_dir, "eeg_scaler.pkl")
                if os.path.exists(s_path): self.adhd_assets['scaler'] = joblib.load(s_path)
            except Exception as e: print(f"⚠️ ADHD Error: {e}")

            # Load Seizure
            try:
                seizure_path = os.path.join(self.models_dir, "Seizure", "seizure_pipeline (1).pkl")
                if os.path.exists(seizure_path): self.seizure_pipeline = joblib.load(seizure_path)
            except Exception as e: print(f"⚠️ Seizure Error: {e}")

    # ------------------------------------------------------------------
    #  HELPERS
    # ------------------------------------------------------------------
    def _extract_schizo_features(self, raw_data, sfreq):
        features = []
        for ch_idx in range(raw_data.shape[0]):
            ch = raw_data[ch_idx, :]
            features.extend([np.mean(ch), np.std(ch), np.var(ch), skew(ch), kurtosis(ch)])
            freqs, psd = signal.welch(ch, fs=sfreq, nperseg=min(256, len(ch)))
            for band in [(0.5,4), (4,8), (8,13), (13,30), (30,50)]:
                features.append(psd[(freqs >= band[0]) & (freqs < band[1])].mean())
        return np.array(features).reshape(1, -1)

    def _get_adhd_features(self, raw):
        raw_copy = raw.copy()
        targets = ['Fp1', 'Fp2', 'F3', 'F4', 'C3', 'C4', 'P3', 'P4', 'O1', 'O2', 
                   'F7', 'F8', 'T7', 'T8', 'P7', 'P8', 'Fz', 'Cz', 'Pz']
        rename = {'T3':'T7', 'T4':'T8', 'T5':'P7', 'T6':'P8'}
        safe_map = {k:v for k,v in rename.items() if k in raw_copy.ch_names}
        if safe_map: mne.rename_channels(raw_copy.info, safe_map)

        try: raw_copy.pick_channels(targets, ordered=True)
        except: pass

        data = raw_copy.get_data()
        if data.shape[0] != 19:
            if data.shape[0] > 19: data = data[:19, :]
            else: return None

        start_idx = 0
        if data.shape[1] > (256 * 30):
            start_idx = 256 * 30 
        data = data[:, start_idx:] 
        
        data = data.T 
        window_size = 128
        windows = []
        for start in range(0, data.shape[0] - window_size, window_size):
            segment = data[start:start+window_size, :]
            mean = np.mean(segment, axis=0)
            std = np.std(segment, axis=0)
            std[std == 0] = 1.0 
            segment_norm = (segment - mean) / std
            windows.append(segment_norm)
            if len(windows) >= 40: break 
        
        if not windows: return None
        X = np.array(windows)
        return X.reshape(X.shape[0], 128, 19, 1)

    def _get_seizure_data(self, raw):
        raw_copy = raw.copy()
        pairs = [('F3', 'C3'), ('C3', 'P3'), ('P3', 'O1'), ('F4', 'C4'), 
                 ('C4', 'P4'), ('P4', 'O2'), ('F7', 'T7'), ('F8', 'T8')]
        
        rename = {'T3':'T7', 'T4':'T8', 'T5':'P7', 'T6':'P8'}
        safe_map = {k:v for k,v in rename.items() if k in raw_copy.ch_names}
        if safe_map: mne.rename_channels(raw_copy.info, safe_map)

        bipolar_data = []
        for (anode, cathode) in pairs:
            if anode in raw_copy.ch_names and cathode in raw_copy.ch_names:
                diff = raw_copy.get_data(picks=[anode])[0] - raw_copy.get_data(picks=[cathode])[0]
                diff = diff * 1e6 
                bipolar_data.append(diff)
            else:
                return None
        return np.array(bipolar_data)

    # ------------------------------------------------------------------
    #  MAIN ANALYSIS
    # ------------------------------------------------------------------
    def analyze_signal(self, file_path):
        results = {}
        try:
            raw = mne.io.read_raw_edf(file_path, preload=True, verbose=False)
            clean_map = {name: name.split('[')[0].strip().replace("EEG ", "").replace("-REF", "") for name in raw.ch_names}
            mne.rename_channels(raw.info, clean_map)
            sfreq = raw.info['sfreq']
            
        except Exception as e:
            return {"Error": {"prediction": "File Load Error", "details": str(e)}}

        # --- SCHIZOPHRENIA ---
        try:
            if 'Schizophrenia' in self.bundles:
                if len(raw.ch_names) < 24:
                    results['Schizophrenia'] = {"prediction": "Error: Need 24 Ch", "confidence": 0}
                else:
                    data = raw.get_data()[:24, :]
                    feats = self._extract_schizo_features(data, sfreq)
                    bundle = self.bundles['Schizophrenia']
                    if bundle.get('imputer'): feats = bundle['imputer'].transform(feats)
                    if bundle.get('scaler'): feats = bundle['scaler'].transform(feats)
                    model = bundle['model']
                    pred = model.predict(feats)[0]
                    conf = 85.5
                    if hasattr(model, "decision_function"):
                        dist = model.decision_function(feats)[0]
                        conf = round((1 / (1 + np.exp(-abs(dist)))) * 100, 2)
                    results['Schizophrenia'] = {"prediction": "Positive (Schizophrenia)" if pred == 1 else "Negative (Healthy)", "confidence": conf}
        except: results['Schizophrenia'] = {"prediction": "Error", "confidence": 0}

        # --- ADHD ---
        try:
            if 'model' in self.adhd_assets:
                X_batch = self._get_adhd_features(raw)
                if X_batch is None:
                    results['ADHD'] = {"prediction": "Error: Missing Channels", "confidence": 0}
                else:
                    preds = self.adhd_assets['model'].predict(X_batch, verbose=0)
                    mean_pred = np.mean(preds, axis=0)
                    prob = mean_pred[0] if mean_pred.shape[-1] == 1 else mean_pred[1]
                    is_pos = prob > 0.5
                    results['ADHD'] = {"prediction": "Positive (ADHD)" if is_pos else "Negative (Healthy)", "confidence": round(float(prob if is_pos else 1-prob) * 100, 2)}
        except: results['ADHD'] = {"prediction": "Error", "confidence": 0}

        # --- SEIZURE (Formatted as Positive/Negative) ---
        try:
            if self.seizure_pipeline:
                bipolar_signals = self._get_seizure_data(raw)
                if bipolar_signals is None:
                    results['Seizure'] = {"prediction": "Error: Missing channels", "confidence": 0}
                else:
                    target_len = 1024
                    total_samples = bipolar_signals.shape[1]
                    if total_samples > target_len:
                        mid_idx = total_samples // 2
                        start_window = max(0, mid_idx - (target_len // 2))
                        input_window = bipolar_signals[:, start_window : start_window + target_len]
                    else:
                        padding = np.zeros((8, target_len - total_samples))
                        input_window = np.concatenate([bipolar_signals, padding], axis=1)
                    
                    label, prob = self.seizure_pipeline.predict(input_window)
                    
                    # Update label format to match others
                    is_pos = label == "Seizure"
                    formatted_label = "Positive (Seizure)" if is_pos else "Negative (Healthy)"
                    
                    # Confidence scaling
                    conf = prob * 100 if is_pos else (1.0 - prob) * 100
                        
                    results['Seizure'] = {"prediction": formatted_label, "confidence": round(conf, 2)}
        except Exception as e:
            results['Seizure'] = {"prediction": "Error", "confidence": 0}

        return results
model_manager = ModelManager()
