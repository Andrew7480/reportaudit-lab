import pytest
import servicio


@pytest.fixture
def client():
    servicio.app.config["TESTING"] = True
    with servicio.app.test_client() as client:
        yield client


def test_inicio(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.get_json()
    assert "servicio" in data
    assert "entorno" in data
    assert "endpoints" in data


def test_reportes(client, monkeypatch):
    def mock_buscar(cliente, ruta_db=None):
        if cliente == "Acme":
            return [(1, "Acme", 100.0)]
        return []

    monkeypatch.setattr(servicio, "buscar_reportes_cliente", mock_buscar)

    resp = client.get("/reportes?cliente=Acme")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["cliente_solicitado"] == "Acme"
    assert data["total_registros"] == 1
    assert len(data["reportes"]) == 1

    resp_empty = client.get("/reportes")
    assert resp_empty.status_code == 200
    data_empty = resp_empty.get_json()
    assert data_empty["total_registros"] == 0


def test_convertir_valido(client, monkeypatch):
    monkeypatch.setattr(servicio, "convertir_a_pdf", lambda archivo: f"{archivo}.pdf")
    resp = client.get("/convertir?archivo=reporte.html")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["archivo_pdf"] == "reporte.html.pdf"


def test_convertir_invalido(client, monkeypatch):
    def mock_convertir_fail(archivo):
        raise ValueError("Nombre de archivo no válido")

    monkeypatch.setattr(servicio, "convertir_a_pdf", mock_convertir_fail)
    resp = client.get("/convertir?archivo=malo.txt")
    assert resp.status_code == 400
    data = resp.get_json()
    assert data["error"] == "Nombre de archivo no válido"
