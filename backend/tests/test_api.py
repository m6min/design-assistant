from fastapi.testclient import TestClient

from app.core.llm_client import FakeLLMClient
from app.main import app
from app.pipeline import DesignPipeline, get_pipeline
from app.retrieval.fake import FakeRetriever


def _fake_pipeline() -> DesignPipeline:
    return DesignPipeline(FakeLLMClient(), FakeRetriever())


app.dependency_overrides[get_pipeline] = _fake_pipeline
client = TestClient(app)


def test_health() -> None:
    assert client.get("/api/health").json() == {"status": "ok"}


def test_generate_with_fakes() -> None:
    res = client.post("/api/generate", json={"prompt": "A minimal book review feed"})
    assert res.status_code == 200
    body = res.json()
    assert body["html"] and body["css"]


def test_edit_with_fakes() -> None:
    res = client.post(
        "/api/edit",
        json={"prompt": "Reduce visual clutter", "html": "<div>Hello</div>", "css": ""},
    )
    assert res.status_code == 200
