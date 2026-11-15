"""
Train Predictive Machine Learning Model for Microgravity Flammability
FireGuard AI - Data Science Pipeline

This script:
1. Loads the unified master dataset (1,219 tests across 9 NASA PSI investigations).
2. Performs feature engineering (categorizes fuels into material families).
3. Trains a Machine Learning Pipeline (Imputer + Scaler + OneHotEncoder + RandomForest).
4. Evaluates performance using Stratified K-Fold Cross Validation.
5. Saves the trained model to `data-science/models/flammability_model.joblib`.
6. Generates evaluation metrics, confusion matrix, and feature importance plots.
"""

import os
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib"
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score

def categorize_fuel(fuel_str: str) -> str:
    """Categorizes raw fuel descriptions into standard material families."""
    f = str(fuel_str).lower()
    if "pmma" in f or "rod" in f or "slab" in f or "film" in f or "sphere" in f:
        return "Solid Polymer (PMMA)"
    elif any(gas in f for gas in ["methane", "ch4", "ethane", "c2h6", "ethylene", "c2h4", "propane", "c3h8", "butane", "c4h10"]):
        return "Gaseous Hydrocarbon"
    elif "droplet" in f or any(liq in f for liq in ["methanol", "heptane", "ethanol", "decane", "isooctane", "propanol", "glycerol", "octane"]):
        return "Liquid Droplet Fuel"
    elif "sibal" in f or "cotton" in f:
        return "Spacecraft Fabric (Cotton-Fiberglass)"
    elif "nomex" in f:
        return "Flame-Resistant Fabric (Nomex)"
    elif any(wire in f for wire in ["kapton", "silicone", "teflon", "pyrell", "lampwick"]):
        return "Wire Insulation / Pyrolysis Material"
    elif "wax" in f or "candle" in f:
        return "Wax / Candle"
    else:
        return "Other Spacecraft Material"

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "data", "processed", "fireguard_master_experiments.csv")
    models_dir = os.path.join(base_dir, "models")
    reports_fig_dir = os.path.join(base_dir, "reports", "figures")
    
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(reports_fig_dir, exist_ok=True)
    
    print(f"Loading master dataset from: {data_path}")
    df = pd.read_csv(data_path)
    print(f"Total experiments loaded: {len(df)}")
    
    # Feature engineering
    df["fuel_category"] = df["fuel"].apply(categorize_fuel)
    
    # Features and target
    feature_cols_num = ["oxygen_percentage", "pressure_kpa", "flow_velocity_cms"]
    feature_cols_cat = ["fuel_category", "gravity_level"]
    target_col = "outcome"
    
    X = df[feature_cols_num + feature_cols_cat]
    y = df[target_col]
    
    print("\nFeature breakdown:")
    print("Numerical features:", feature_cols_num)
    print("Categorical features:", feature_cols_cat)
    print("\nTarget distribution:")
    print(y.value_counts())
    
    # Preprocessing pipelines
    num_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])
    
    cat_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])
    
    preprocessor = ColumnTransformer([
        ("num", num_pipeline, feature_cols_num),
        ("cat", cat_pipeline, feature_cols_cat)
    ])
    
    classifier = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_split=4,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42
    )
    
    full_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", classifier)
    ])
    
    # Cross-validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(full_pipeline, X, y, cv=cv, scoring="accuracy")
    cv_f1 = cross_val_score(full_pipeline, X, y, cv=cv, scoring="f1_macro")
    
    print(f"\n5-Fold Cross Validation Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
    print(f"5-Fold Cross Validation Macro F1: {cv_f1.mean():.4f} (+/- {cv_f1.std():.4f})")
    
    # Train / Test split for detailed metrics & confusion matrix
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    full_pipeline.fit(X_train, y_train)
    y_pred = full_pipeline.predict(X_test)
    
    report_dict = classification_report(y_test, y_pred, output_dict=True)
    report_text = classification_report(y_test, y_pred)
    print("\nTest Set Classification Report:")
    print(report_text)
    
    # Re-fit full pipeline on entire dataset for maximum operational accuracy
    full_pipeline.fit(X, y)
    
    # Save model pipeline
    model_path = os.path.join(models_dir, "flammability_model.joblib")
    joblib.dump(full_pipeline, model_path)
    print(f"Trained model pipeline saved to: {model_path}")
    
    # Save metadata JSON
    metadata = {
        "model_type": "RandomForestClassifier Pipeline",
        "n_samples": len(df),
        "target_classes": sorted(list(y.unique())),
        "numerical_features": feature_cols_num,
        "categorical_features": feature_cols_cat,
        "fuel_categories": sorted(list(df["fuel_category"].unique())),
        "cv_accuracy_mean": round(float(cv_scores.mean()), 4),
        "cv_accuracy_std": round(float(cv_scores.std()), 4),
        "cv_f1_macro_mean": round(float(cv_f1.mean()), 4),
        "cv_f1_macro_std": round(float(cv_f1.std()), 4),
        "test_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "test_f1_macro": round(float(f1_score(y_test, y_pred, average="macro")), 4),
        "training_date": pd.Timestamp.now().isoformat()
    }
    metadata_path = os.path.join(models_dir, "model_metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Model metadata saved to: {metadata_path}")
    
    # Plot Confusion Matrix
    labels = sorted(list(y.unique()))
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    plt.figure(figsize=(7, 6))
    ax = sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
    ax.set_xticks(np.arange(len(labels)) + 0.5, labels=labels)
    ax.set_yticks(np.arange(len(labels)) + 0.5, labels=labels)
    plt.title("FireGuard AI - Flammability Model Confusion Matrix (Test Set)")
    plt.xlabel("Predicted Outcome")
    plt.ylabel("True Outcome")
    plt.tight_layout()
    cm_path = os.path.join(reports_fig_dir, "model_confusion_matrix.png")
    plt.savefig(cm_path, dpi=300)
    plt.close()
    print(f"Confusion matrix figure saved to: {cm_path}")
    
    # Plot Feature Importance
    fitted_preprocessor = full_pipeline.named_steps["preprocessor"]
    fitted_classifier = full_pipeline.named_steps["classifier"]
    
    cat_feature_names = list(fitted_preprocessor.named_transformers_["cat"].named_steps["encoder"].get_feature_names_out(feature_cols_cat))
    all_feature_names = feature_cols_num + cat_feature_names
    importances = fitted_classifier.feature_importances_
    
    fi_df = pd.DataFrame({
        "feature": all_feature_names,
        "importance": importances
    }).sort_values("importance", ascending=False)
    
    plt.figure(figsize=(9, 6))
    sns.barplot(data=fi_df.head(10), x="importance", y="feature", hue="feature", palette="viridis", legend=False)
    plt.title("FireGuard AI - Top 10 Most Predictive Features for Space Flammability")
    plt.xlabel("Feature Importance (Gini Impurity)")
    plt.ylabel("Engineered Feature")
    plt.tight_layout()
    fi_path = os.path.join(reports_fig_dir, "model_feature_importance.png")
    plt.savefig(fi_path, dpi=300)
    plt.close()
    print(f"Feature importance figure saved to: {fi_path}")

if __name__ == "__main__":
    main()
