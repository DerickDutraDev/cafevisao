"""Teste de integração com contas temporárias e esquema exclusivo no Supabase local."""
import io
import json
import os
from pathlib import Path
from uuid import uuid4

import httpx
import numpy as np
import onnx
import psycopg
import pytest
from fastapi.testclient import TestClient
from onnx import TensorProto, helper
from PIL import Image

from src.main import app
from worker import process_one


def test_pilot_matches_pytorch_reference(isolated_schema, accounts, monkeypatch):
    root = Path(__file__).resolve().parents[2]
    monkeypatch.setenv("MODEL_DIR", str(root / "models"))
    monkeypatch.setenv("MODEL_CONFIDENCE_THRESHOLD", "0.75")
    # Same deterministic input as export_arabica.py. Reference from native timm.
    pixels = np.random.default_rng(42).integers(0, 256, (251, 163, 3), dtype=np.uint8)
    photo = io.BytesIO()
    Image.fromarray(pixels).save(photo, "PNG")
    client = TestClient(app)
    owner = accounts[0]
    submitted = client.post("/analyses", headers=owner, data={"species": "arabica"},
                            files={"image": ("paridade.png", photo.getvalue(), "image/png")})
    assert submitted.status_code == 202
    identifier = submitted.json()["id"]
    assert process_one(identifier)
    result = client.get("/analyses/" + identifier, headers=owner).json()
    assert result["status"] == "completed"
    assert result["diagnosis"] == "Mancha de Phoma"
    assert result["confidence"] == pytest.approx(0.7950768, abs=0.0001)


@pytest.fixture
def isolated_schema(monkeypatch):
    name = "test_" + uuid4().hex
    ddl = (Path(__file__).resolve().parents[2] / "supabase/migrations/202612210001_analyses.sql").read_text()
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as db:
        db.execute(ddl.replace("cafevisao", name))
        monkeypatch.setenv("CAFE_PG_OPTIONS", "-c search_path=" + name)
        try:
            yield
        finally:
            db.execute(psycopg.sql.SQL("drop schema {} cascade").format(psycopg.sql.Identifier(name)))


@pytest.fixture
def accounts():
    url = os.environ["SUPABASE_URL"] + "/auth/v1"
    admin = os.environ["TEST_SERVICE_ROLE_KEY"]
    admin_headers = {"apikey": admin, "Authorization": "Bearer " + admin}
    ids, tokens = [], []
    try:
        for _ in range(2):
            credentials = {"email": f"test-{uuid4()}@example.com", "password": str(uuid4())}
            res = httpx.post(url + "/admin/users", headers=admin_headers,
                             json={**credentials, "email_confirm": True})
            res.raise_for_status()
            ids.append(res.json()["id"])
            login = httpx.post(url + "/token?grant_type=password", json=credentials,
                               headers={"apikey": os.environ["SUPABASE_ANON_KEY"]})
            login.raise_for_status()
            tokens.append({"Authorization": "Bearer " + login.json()["access_token"]})
        yield tokens
    finally:
        for identifier in ids:
            httpx.delete(url + "/admin/users/" + identifier, headers=admin_headers).raise_for_status()


def write_model(root):
    directory = root / "arabica"
    directory.mkdir()
    (directory / "labels.json").write_text(json.dumps([{"name": "Fixture", "recommendation": "Teste"}]))
    input_node = helper.make_tensor_value_info("rgb", TensorProto.FLOAT, [1, 3, 8, 8])
    output_node = helper.make_tensor_value_info("scores", TensorProto.FLOAT, [1, 1])
    const = helper.make_tensor("value", TensorProto.FLOAT, [1, 1], [1])
    graph = helper.make_graph([helper.make_node("Constant", [], ["scores"], value=const)],
                              "fixture", [input_node], [output_node])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)], ir_version=8)
    onnx.save(model, directory / "model.onnx")


def test_analysis_lifecycle(isolated_schema, accounts, tmp_path, monkeypatch):
    client = TestClient(app)
    owner, stranger = accounts
    monkeypatch.setenv("MODEL_DIR", str(tmp_path))
    write_model(tmp_path)
    photo = io.BytesIO()
    Image.new("RGB", (8, 8), "green").save(photo, "PNG")
    files = {"image": ("folha.png", photo.getvalue(), "image/png")}
    assert client.get("/analyses").status_code == 401
    for species, expected in [("arabica", "completed"), ("conilon", "failed")]:
        response = client.post("/analyses", files=files, headers=owner,
                               data={"species": species, "soil_ph": "6.2"})
        assert response.status_code == 202, response.text
        row = response.json()
        assert row["status"] == "pending"
        path = "/analyses/" + row["id"]
        assert client.get(path + "/report", headers=owner).status_code == 409
        assert process_one(row["id"])
        assert not process_one(row["id"])
        result = client.get(path, headers=owner).json()
        assert result["status"] == expected
        for suffix in ("", "/events", "/report"):
            assert client.get(path + suffix, headers=stranger).status_code == 404
        event = client.get(path + "/events", headers=owner)
        assert json.loads(event.text.removeprefix("data: "))["status"] == expected
        if expected == "completed":
            assert result["diagnosis"] == "Fixture"
            assert client.get(path + "/report", headers=owner).content.startswith(b"%PDF")
        else:
            assert result["diagnosis"] is None
    assert len(client.get("/analyses", headers=owner).json()) == 2
    assert client.get("/analyses", headers=stranger).json() == []
    for data in ({"species": "robusta"}, {"species": "arabica", "soil_ph": 15}):
        assert client.post("/analyses", files=files, headers=owner, data=data).status_code == 422
