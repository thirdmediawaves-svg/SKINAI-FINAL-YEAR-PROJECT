"""NEXT PHASE: train the skin-type CNN with transfer learning (MobileNetV2).

This script is ready for when the dataset is collected. It is NOT needed to run the prototype.

Dataset layout (one folder per class, face photos already cropped):
    ml/data/skin_type/train/{oily,dry,normal,combination}/*.jpg
    ml/data/skin_type/val/{oily,dry,normal,combination}/*.jpg
    ml/data/skin_type/test/{oily,dry,normal,combination}/*.jpg

Install:  pip install tensorflow scikit-learn
Run:      python ml/train_skin_model.py
Output:   ml/models/skin_type_mobilenetv2.keras  +  ml/models/report.txt
"""
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix

DATA = Path(__file__).parent / "data" / "skin_type"
OUT = Path(__file__).parent / "models"
IMG = 224                     # MobileNetV2 input size (same as the backend pre-processing)
BATCH = 32
CLASSES = ["combination", "dry", "normal", "oily"]   # alphabetical = Keras folder order


def load(split, shuffle):
    return tf.keras.utils.image_dataset_from_directory(
        DATA / split, labels="inferred", label_mode="categorical", class_names=CLASSES,
        image_size=(IMG, IMG), batch_size=BATCH, shuffle=shuffle, seed=42)


def build_model():
    # 1) data augmentation: more variety from a small dataset
    augment = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.08),
        tf.keras.layers.RandomZoom(0.1),
        tf.keras.layers.RandomBrightness(0.15),
    ], name="augmentation")

    # 2) pre-trained base (ImageNet weights) - frozen at first = transfer learning
    base = tf.keras.applications.MobileNetV2(input_shape=(IMG, IMG, 3), include_top=False, weights="imagenet")
    base.trainable = False

    # 3) new layers: Global Average Pooling -> Dropout -> Dense softmax (one of 4 skin types)
    inputs = tf.keras.Input(shape=(IMG, IMG, 3))
    x = augment(inputs)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.3)(x)
    outputs = tf.keras.layers.Dense(len(CLASSES), activation="softmax")(x)
    return tf.keras.Model(inputs, outputs), base


def main():
    train, val, test = load("train", True), load("val", False), load("test", False)
    model, base = build_model()

    # Stage 1: train only the new layers
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss="categorical_crossentropy", metrics=["accuracy"])
    stop = tf.keras.callbacks.EarlyStopping(patience=4, restore_best_weights=True)
    model.fit(train, validation_data=val, epochs=15, callbacks=[stop])

    # Stage 2: fine-tune the top blocks of MobileNetV2 with a small learning rate
    base.trainable = True
    for layer in base.layers[:-30]:
        layer.trainable = False
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5), loss="categorical_crossentropy", metrics=["accuracy"])
    model.fit(train, validation_data=val, epochs=10, callbacks=[stop])

    # Evaluate (NFR-02 target: at least 80% accuracy on the test set)
    y_true, y_pred = [], []
    for images, labels in test:
        y_true += list(np.argmax(labels.numpy(), axis=1))
        y_pred += list(np.argmax(model.predict(images, verbose=0), axis=1))
    report = classification_report(y_true, y_pred, target_names=CLASSES, digits=3)
    matrix = confusion_matrix(y_true, y_pred)
    print(report, matrix, sep="\n")

    OUT.mkdir(exist_ok=True)
    model.save(OUT / "skin_type_mobilenetv2.keras")
    (OUT / "report.txt").write_text(report + "\nConfusion matrix:\n" + str(matrix))

    # Fairness (NFR-03): accuracy per Fitzpatrick type. Optional file ml/data/skin_type/fitzpatrick.csv with
    # one line per test image:  filename,type   (type = I..VI). Written to report.json, which the admin
    # dashboard's "Model report" page reads (backend/app/services/model_report.py).
    overall = float(np.mean(np.array(y_true) == np.array(y_pred)))
    per_type = {}
    labels_file = DATA / "fitzpatrick.csv"
    if labels_file.exists():
        fitz = dict(line.strip().split(",") for line in labels_file.read_text().splitlines() if "," in line)
        files = test.file_paths if hasattr(test, "file_paths") else []
        buckets = {}
        for path, t, p in zip(files, y_true, y_pred):
            ft = fitz.get(Path(path).name)
            if ft:
                buckets.setdefault(ft, []).append(t == p)
        per_type = {k: {"n": len(v), "accuracy": round(float(np.mean(v)), 3)} for k, v in sorted(buckets.items())}
    json.dump({
        "trained": True, "model": "MobileNetV2 transfer learning", "classes": CLASSES,
        "test_images": len(y_true), "accuracy": round(overall, 3), "target": 0.80,
        "classification_report": report, "confusion_matrix": matrix.tolist(),
        "per_fitzpatrick": per_type, "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }, open(OUT / "report.json", "w"), indent=2)


if __name__ == "__main__":
    main()
