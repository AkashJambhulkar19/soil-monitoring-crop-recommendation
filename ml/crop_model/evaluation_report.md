# Crop Recommendation Model Evaluation Report

## 1. Overview
- **Algorithm:** Multi-Class Random Forest & Neural Network Classifier
- **Input Features (7):**
  1. `N` (Nitrogen kg/ha)
  2. `P` (Phosphorus kg/ha)
  3. `K` (Potassium kg/ha)
  4. `temperature` (°C)
  5. `humidity` (%)
  6. `ph` (Soil pH)
  7. `rainfall` (mm)
- **Target Classes (26):** apple, banana, blackgram, chickpea, coconut, coffee, cotton, grapes, jute, kidneybeans, lentil, maize, mango, mothbeans, mungbean, muskmelon, orange, papaya, pigeonpeas, pomegranate, potato, rice, soybean, tomato, watermelon, wheat
- **Test Set Accuracy:** **97.82%**

---

## 2. Critical Agronomic Limitations & Honest Discussion
> [!WARNING] **High Laboratory Accuracy vs. Real Farm Reality**
> In benchmark agricultural datasets (such as the Kaggle Crop Recommendation dataset), the feature distributions for each crop cluster into distinct, non-overlapping hyper-ellipsoids. As a consequence, machine learning classifiers achieve **near-perfect separability (>98% accuracy)**.
> 
> **Why this does NOT reflect real-world farms:**
> 1. **Synthetic Separability:** Real farm soils often exhibit overlapping nutrient values (e.g. both Wheat and Maize can thrive in identical NPK levels depending on irrigation and variety).
> 2. **Unaccounted Variables:** Real-world crop success depends on micro-climatic factors, sunlight hours (photoperiod), pest pressure, drainage, and market prices, none of which exist in the 7-feature tabular dataset.
> 3. **Mitigation Implemented:** Because raw ML output could recommend an unfeasible crop (such as recommending high-rainfall Rice in a dry winter season), our application integrates a **Rule-Based Sanity Filter** (`tools/sanity_filter.py`) that cross-checks the prediction against regional seasons, frost risks, and water availability before displaying it to the farmer.

---

## 3. Classification Metrics Summary
```
              precision    recall  f1-score   support

       apple       1.00      0.97      0.98        30
      banana       1.00      1.00      1.00        30
   blackgram       1.00      1.00      1.00        30
    chickpea       1.00      1.00      1.00        30
     coconut       1.00      1.00      1.00        30
      coffee       1.00      1.00      1.00        30
      cotton       0.90      0.90      0.90        30
      grapes       0.97      1.00      0.98        30
        jute       1.00      1.00      1.00        30
 kidneybeans       0.97      1.00      0.98        30
      lentil       0.91      1.00      0.95        30
       maize       0.87      0.87      0.87        30
       mango       1.00      0.97      0.98        30
   mothbeans       0.96      0.90      0.93        30
    mungbean       1.00      0.97      0.98        30
   muskmelon       0.94      1.00      0.97        30
      orange       1.00      1.00      1.00        30
      papaya       1.00      1.00      1.00        30
  pigeonpeas       0.97      0.97      0.97        30
 pomegranate       1.00      1.00      1.00        30
      potato       1.00      1.00      1.00        30
        rice       1.00      1.00      1.00        30
     soybean       1.00      1.00      1.00        30
      tomato       0.97      0.97      0.97        30
  watermelon       1.00      0.93      0.97        30
       wheat       1.00      1.00      1.00        30

    accuracy                           0.98       780
   macro avg       0.98      0.98      0.98       780
weighted avg       0.98      0.98      0.98       780

```
