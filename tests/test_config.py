from src.config import DATA_DIR, ROOT, free_gb


def test_data_dir_existe():
    assert DATA_DIR.is_dir()


def test_data_fuera_de_git():
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/" in gitignore
    assert ".env" in gitignore


def test_free_gb_es_positivo():
    assert free_gb(DATA_DIR) > 0