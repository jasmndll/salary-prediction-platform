import pytest

from ml.predict import predict


@pytest.fixture
def profile_payload():
    return {
        "Age": 35,
        "BusinessTravel": "Travel_Rarely",
        "Department": "Research & Development",
        "DistanceFromHome": 7,
        "Education": 3,
        "EducationField": "Life Sciences",
        "EnvironmentSatisfaction": 3,
        "Gender": "Male",
        "JobInvolvement": 3,
        "JobRole": "Research Scientist",
        "JobSatisfaction": 3,
        "MaritalStatus": "Married",
        "NumCompaniesWorked": 2,
        "OverTime": "No",
        "PerformanceRating": 3,
        "RelationshipSatisfaction": 3,
        "StockOptionLevel": 1,
        "TotalWorkingYears": 10,
        "TrainingTimesLastYear": 3,
        "WorkLifeBalance": 3,
        "YearsAtCompany": 5,
        "YearsInCurrentRole": 3,
        "YearsSinceLastPromotion": 1,
        "YearsWithCurrManager": 3,
    }


@pytest.fixture
def benchmark_payload(profile_payload):
    payload = profile_payload.copy()
    payload["JobLevel"] = 2
    payload["variant"] = "benchmark"
    return payload


def test_valid_profile_default_variant(profile_payload):
    result = predict(profile_payload)
    assert set(result.keys()) == {"variant", "estimate", "low", "high", "period"}
    assert result["variant"] == "profile"
    assert result["period"] == "month"
    assert result["low"] <= result["estimate"] <= result["high"]
    assert result["low"] % 10 == 0
    assert result["estimate"] % 10 == 0
    assert result["high"] % 10 == 0


def test_valid_benchmark_variant(benchmark_payload):
    result = predict(benchmark_payload)
    assert set(result.keys()) == {"variant", "estimate", "low", "high", "period"}
    assert result["variant"] == "benchmark"
    assert result["period"] == "month"
    assert result["low"] <= result["estimate"] <= result["high"]
    assert result["low"] % 10 == 0
    assert result["estimate"] % 10 == 0
    assert result["high"] % 10 == 0


def test_unknown_category(profile_payload):
    payload = profile_payload.copy()
    payload["Department"] = "Marketing"
    with pytest.raises(ValueError, match="Unknown category for 'Department'"):
        predict(payload)


def test_missing_field(benchmark_payload):
    payload = benchmark_payload.copy()
    del payload["JobLevel"]
    with pytest.raises(ValueError, match="Missing required field: 'JobLevel'"):
        predict(payload)


def test_out_of_range_number(profile_payload):
    payload = profile_payload.copy()
    payload["Age"] = 99
    with pytest.raises(ValueError, match="out of allowed range"):
        predict(payload)


def test_unknown_variant(profile_payload):
    payload = profile_payload.copy()
    payload["variant"] = "enterprise"
    with pytest.raises(ValueError, match="Unknown variant"):
        predict(payload)
