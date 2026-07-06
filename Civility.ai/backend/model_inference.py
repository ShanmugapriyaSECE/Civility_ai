import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

# Load trained model
model = DistilBertForSequenceClassification.from_pretrained("civility_model")
tokenizer = DistilBertTokenizer.from_pretrained("civility_model")

model.eval()

def predict_model(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    
    with torch.no_grad():
        outputs = model(**inputs)

    probs = torch.sigmoid(outputs.logits)[0].numpy()

    return {
        "cyberbullying": int(probs[0]*100),
        "harassment": int(probs[1]*100),
        "threat": int(probs[2]*100),
        "profanity": int(probs[3]*100)
    }