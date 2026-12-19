import json
import os
import sys

import joblib
import numpy as np
import pandas as pd

# Path configuration
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT_DIR = os.path.abspath(os.path.join(_CURRENT_DIR, ".."))
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

_ARTIFACTS_DIR = os.path.join(_CURRENT_DIR, "artifacts")
_MODEL_PATH = os.path.join(_ARTIFACTS_DIR, "salary_model.joblib")
_SCHEMA_PATH = os.path.join(_CURRENT_DIR, "schema.json")

# Module-level caching for model artifact and schema
_ARTIFACT = None
_SCHEMA = None


def _load_artifacts():
    global _ARTIFACT, _SCHEMA
    if _ARTIFACT is None:
        if not os.path.exists(_MODEL_PATH):
            raise FileNotFoundError(f"Model artifact not found at {_MODEL_PATH}")
        _ARTIFACT = joblib.load(_MODEL_PATH)
    if _SCHEMA is None:
        if not os.path.exists(_SCHEMA_PATH):
            raise FileNotFoundError(f"Schema file not found at {_SCHEMA_PATH}")
        with open(_SCHEMA_PATH, "r", encoding="utf-8") as f:
            _SCHEMA = json.load(f)
    return _ARTIFACT, _SCHEMA


def validate_payload(payload: dict, schema: dict) -> str:
    """Validate payload variant, required fields, categories, and numeric bounds."""
    if not isinstance(payload, dict):
        raise ValueError(f"Payload must be a dictionary, got {type(payload).__name__}")

    allowed_variants = schema.get("allowed_variants", ["benchmark", "profile"])
    default_variant = schema.get("default_variant", "profile")
    variant = payload.get("variant", default_variant)
    if not isinstance(variant, str) or variant not in allowed_variants:
        raise ValueError(
            f"Unknown variant: '{variant}'. Allowed variants are: {allowed_variants}"
        )

    v_schema = schema["variants"][variant]
    required_fields = v_schema["required_fields"]

    # Check for missing required fields
    for col in required_fields:
        if col not in payload:
            raise ValueError(f"Missing required field: '{col}'")

    # Validate categorical fields
    for col, allowed_categories in v_schema.get("categorical", {}).items():
        val = payload[col]
        if str(val) not in allowed_categories:
            raise ValueError(
                f"Unknown category for '{col}': '{val}'. Allowed categories are: {allowed_categories}"
            )

    # Validate numeric fields against min and max bounds
    for col, bounds in v_schema.get("numeric", {}).items():
        val = payload[col]
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise ValueError(f"Numeric field '{col}' must be a number, got {type(val).__name__}")
        min_val = bounds["min"]
        max_val = bounds["max"]
        if val < min_val or val > max_val:
            raise ValueError(
                f"Numeric field '{col}' value {val} is out of allowed range [{min_val}, {max_val}]"
            )

    return variant


def predict(payload: dict) -> dict:
    """Predict monthly income estimate and range (low, high) for the selected variant.

    Variant is selected via payload['variant'] ('benchmark' or 'profile', default 'profile').
    Outputs are rounded to the nearest 10 with guaranteed low <= estimate <= high.
    """
    artifact, schema = _load_artifacts()
    variant = validate_payload(payload, schema)

    v_bundle = artifact["variants"][variant]
    pipeline = v_bundle["pipeline"]
    feature_columns = v_bundle["feature_columns"]
    q25 = v_bundle["residual_quantiles"]["q25"]
    q75 = v_bundle["residual_quantiles"]["q75"]

    input_data = {col: [payload[col]] for col in feature_columns}
    df_input = pd.DataFrame(input_data)

    pred_log = float(pipeline.predict(df_input)[0])
    raw_low = float(np.exp(pred_log + q25))
    raw_est = float(np.exp(pred_log))
    raw_high = float(np.exp(pred_log + q75))

    low, estimate, high = sorted(
        [
            int(round(raw_low, -1)),
            int(round(raw_est, -1)),
            int(round(raw_high, -1)),
        ]
    )

    return {
        "variant": variant,
        "estimate": estimate,
        "low": low,
        "high": high,
        "period": "month",
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ml/predict.py <path_to_payload_json>")
        sys.exit(1)

    json_path = sys.argv[1]
    if not os.path.exists(json_path):
        print(f"Error: file not found at {json_path}")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        payload_data = json.load(f)

    result = predict(payload_data)
    print(json.dumps(result, indent=2))
