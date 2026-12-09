import os
import sqlite3
import pytest
from pathlib import Path

import reporte_auditoria


def test_cargar_configuracion(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text("servicio:\n  nombre: 'TestService'\n", encoding="utf-8")
    cfg = reporte_auditoria.cargar_configuracion(config_file)
    assert cfg["servicio"]["nombre"] == "TestService"


def test_buscar_reportes_cliente(tmp_path):
    db_file = tmp_path / "test_reportes.db"
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE reportes (id INTEGER, cliente TEXT, monto REAL)")
    cursor.execute("INSERT INTO reportes VALUES (1, 'Acme Corp', 1500.0)")
    cursor.execute("INSERT INTO reportes VALUES (2, 'Acme Corp', 2500.0)")
    cursor.execute("INSERT INTO reportes VALUES (3, 'Beta Inc', 500.0)")
    conn.commit()
    conn.close()

    res_acme = reporte_auditoria.buscar_reportes_cliente("Acme Corp", ruta_db=str(db_file))
    assert len(res_acme) == 2

    res_beta = reporte_auditoria.buscar_reportes_cliente("Beta Inc", ruta_db=str(db_file))
    assert len(res_beta) == 1

    res_empty = reporte_auditoria.buscar_reportes_cliente("NonExistent", ruta_db=str(db_file))
    assert len(res_empty) == 0


def test_convertir_a_pdf_valido(tmp_path):
    pdf_name = reporte_auditoria.convertir_a_pdf("reporte_test.html")
    assert pdf_name == "reporte_test.html.pdf"


def test_convertir_a_pdf_invalido():
    with pytest.raises(ValueError, match="Nombre de archivo no válido"):
        reporte_auditoria.convertir_a_pdf("../reporte.html")

    with pytest.raises(ValueError, match="Nombre de archivo no válido"):
        reporte_auditoria.convertir_a_pdf("reporte.txt")


def test_hash_password_legacy():
    pwd_hash = reporte_auditoria.hash_password_legacy("Secret123")
    assert ":" in pwd_hash
    partes = pwd_hash.split(":")
    assert len(partes) == 2
    assert len(partes[0]) == 32  # 16 bytes hex
    assert len(partes[1]) == 64  # sha256 hex


def test_notificar_cliente(monkeypatch):
    monkeypatch.setattr(reporte_auditoria, "NOTIFICATION_API_KEY", "test-key")
    assert reporte_auditoria.notificar_cliente("test@example.com", "Hola") is True

    monkeypatch.setattr(reporte_auditoria, "NOTIFICATION_API_KEY", "")
    assert reporte_auditoria.notificar_cliente("test@example.com", "Hola") is True
