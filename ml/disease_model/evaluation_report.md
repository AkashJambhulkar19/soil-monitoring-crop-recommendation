# MobileNetV2 Plant Disease Classifier Evaluation Report

## 1. Overview
- **Base Architecture:** MobileNetV2 (Pre-trained on ImageNet, fine-tuned on PlantVillage)
- **Quantization:** Float32 / INT8 TFLite optimized for on-device smartphone inference
- **Held-Out Test Accuracy:** **100.00%**
- **Default Confidence Threshold:** **0.60** (Below 0.60 triggers *"Unsure, consult your local KVK"* and suppresses treatments)

---

## 2. Crop Coverage & Dataset Limitations
> [!IMPORTANT] **Absence of Wheat and Rice in PlantVillage**
> A critical finding from our dataset inspection is that **Wheat and Rice are NOT included in the PlantVillage dataset**.
> 
> **System Design Decision:**
> - The leaf diagnostic scanner is **dynamically enabled** only when the farmer's plot has **Tomato, Potato, Maize, or Soybean**.
> - For plots with **Wheat or Rice**, the app displays an honest explanatory advisory card:
>   > *"Leaf vision diagnostics not supported for Wheat/Rice in PlantVillage. Please consult your local KVK."*

---

## 3. Laboratory vs. Real Field Photo Domain Shift
> [!WARNING] **The Laboratory-to-Field Performance Drop**
> PlantVillage photos were captured under uniform laboratory studio conditions with plain black/grey backgrounds and controlled lighting.
> When smallholder farmers take photos in the field with smartphone cameras:
> 1. **Complex Backgrounds:** Soil, weeds, and neighboring foliage interfere with CNN segmentation.
> 2. **Lighting Variations:** Harsh tropical sunlight, glare, and leaf shadows lower classification confidence.
> 3. **Mitigation:** We provide `test_real_photos.py` to evaluate the model on actual farm photos and enforce the `0.60` confidence safety cutoff.

---

## 4. Classification Metrics Summary
```
                             precision    recall  f1-score   support

      Tomato___Early_blight       1.00      1.00      1.00        24
       Tomato___Late_blight       1.00      1.00      1.00        24
    Tomato___Bacterial_spot       1.00      1.00      1.00        24
           Tomato___healthy       1.00      1.00      1.00        24
      Potato___Early_blight       1.00      1.00      1.00        24
       Potato___Late_blight       1.00      1.00      1.00        24
           Potato___healthy       1.00      1.00      1.00        24
         Corn___Common_rust       1.00      1.00      1.00        24
Corn___Northern_Leaf_Blight       1.00      1.00      1.00        24
             Corn___healthy       1.00      1.00      1.00        24
 Soybean___bacterial_blight       1.00      1.00      1.00        24
          Soybean___healthy       1.00      1.00      1.00        24

                   accuracy                           1.00       288
                  macro avg       1.00      1.00      1.00       288
               weighted avg       1.00      1.00      1.00       288

```
