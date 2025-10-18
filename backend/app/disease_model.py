# backend/app/disease_model.py
import os
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np
# backend/app/disease_model.py
import random
from pathlib import Path

# A few example diseases and advice
DISEASES = [
    {"disease": "Leaf Blight", "advice": "Spray recommended fungicide and avoid overwatering."},
    {"disease": "Powdery Mildew", "advice": "Use sulfur-based spray and ensure good airflow."},
    {"disease": "Rust", "advice": "Remove affected leaves and use resistant varieties."},
    {"disease": "Healthy", "advice": "No issues detected. Maintain good practices."}
]

def predict_from_image(image_path: Path):
    """
    Mock prediction: randomly selects a disease with fake confidence.
    """
    result = random.choice(DISEASES)
    confidence = round(random.uniform(0.70, 0.99), 2)  # 70–99%
    return {
    "disease": result["disease"],
    "confidence": confidence,
    "advice": result["advice"]
}



MODEL_PATH = "backend/app/models/disease_cnn.h5"
os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

def get_or_train_stub():
    if not os.path.exists(MODEL_PATH):
        from tensorflow.keras import layers, models
        model = models.Sequential([
            layers.Input(shape=(128,128,3)),
            layers.Conv2D(8,3,activation='relu'), layers.MaxPooling2D(2),
            layers.Conv2D(16,3,activation='relu'), layers.MaxPooling2D(2),
            layers.Flatten(),
            layers.Dense(16, activation='relu'),
            layers.Dense(3, activation='softmax')
        ])
        model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
        model.save(MODEL_PATH)
    return load_model(MODEL_PATH)

def predict_from_image(img_path):
    model = get_or_train_stub()
    img = image.load_img(img_path, target_size=(128,128))
    arr = image.img_to_array(img) / 255.0
    arr = np.expand_dims(arr, axis=0)
    preds = model.predict(arr)
    pred_idx = np.argmax(preds, axis=1)[0]
    classes = ["healthy", "disease_A", "disease_B"]
    return {"class": classes[pred_idx], "scores": preds.tolist()}
