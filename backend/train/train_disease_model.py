# backend/train/train_disease_model.py
"""
Train a plant disease detector using transfer learning (EfficientNetB0).
Directory structure:
  data/
    train/
      healthy/
      diseaseA/
      diseaseB/
    val/
      healthy/
      diseaseA/
      diseaseB/

Usage:
  python train_disease_model.py --data_dir /path/to/data --output ../app/models/disease_cnn.h5 --epochs 5
"""
import argparse
import tensorflow as tf
import os

def build_and_train(data_dir, output_path, img_size=224, batch_size=32, epochs=5):
    train_dir = os.path.join(data_dir, "train")
    val_dir   = os.path.join(data_dir, "val")

    train_ds = tf.keras.preprocessing.image_dataset_from_directory(
        train_dir, image_size=(img_size,img_size), batch_size=batch_size)
    val_ds = tf.keras.preprocessing.image_dataset_from_directory(
        val_dir, image_size=(img_size,img_size), batch_size=batch_size)

    class_names = train_ds.class_names
    print("Detected classes:", class_names)

    base_model = tf.keras.applications.EfficientNetB0(include_top=False, input_shape=(img_size,img_size,3), weights='imagenet')
    base_model.trainable = False

    inputs = tf.keras.Input(shape=(img_size,img_size,3))
    x = tf.keras.applications.efficientnet.preprocess_input(inputs)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.3)(x)
    outputs = tf.keras.layers.Dense(len(class_names), activation='softmax')(x)

    model = tf.keras.Model(inputs, outputs)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-4), loss='sparse_categorical_crossentropy', metrics=['accuracy'])

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(output_path, monitor='val_accuracy', save_best_only=True),
        tf.keras.callbacks.EarlyStopping(monitor='val_accuracy', patience=3, restore_best_weights=True)
    ]

    model.fit(train_ds, validation_data=val_ds, epochs=epochs, callbacks=callbacks)
    print("✅ Training done. Model saved at:", output_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", required=True, help="Path to dataset with train/val subfolders")
    parser.add_argument("--output", default="../app/models/disease_cnn.h5", help="Output model file")
    parser.add_argument("--epochs", type=int, default=5)
    args = parser.parse_args()
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    build_and_train(args.data_dir, args.output, epochs=args.epochs)
