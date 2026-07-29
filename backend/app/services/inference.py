import joblib

_model = None

def load_model(path):
    global _model
    _model = joblib.load(path)
    return _model

def get_model():
    return _model

def predict(df):
    return float(_model.predict(df)[0])