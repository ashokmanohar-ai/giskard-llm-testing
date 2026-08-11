import pytest

from giskard_testing.datasets import create_giskard_dataset
from giskard_testing.giskard_adapter import wrap_service


pytestmark = pytest.mark.giskard


def test_stable_giskard_model_and_dataset_contract(service):
    pytest.importorskip("giskard")
    records = [
        {
            "question": "What is the refund period?",
            "reference_answer": "30 days.",
        }
    ]
    model = wrap_service(service)
    dataset = create_giskard_dataset(records, name="Adapter smoke test")
    prediction = model.predict(dataset).prediction[0]
    assert "30 days" in prediction

