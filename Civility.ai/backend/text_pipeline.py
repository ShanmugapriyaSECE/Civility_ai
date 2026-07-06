from model_inference import predict_model
from rule_engine import rule_engine

def process_text(text):
    model_output = predict_model(text)
    rule_output = rule_engine(text)

    return {**model_output, **rule_output}