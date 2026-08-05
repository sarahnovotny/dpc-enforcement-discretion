# tests/test_collect_cso_macro.py
import collect_cso_macro as cso


def test_parse_jsonstat_year_value():
    payload = {
        "dimension": {
            "TLIST(A1)": {"category": {"index": {"2022": 0, "2023": 1},
                                       "label": {"2022": "2022", "2023": "2023"}}},
        },
        "id": ["TLIST(A1)"], "size": [2],
        "value": [273000.0, 312000.0],
    }
    out = cso.parse_jsonstat(payload, value_label="modified GNI")
    assert out[2022] == 273000.0 and out[2023] == 312000.0


def test_cat_index_to_dict_list_form():
    """Test list-form category index normalisation (production API path)."""
    idx_list = ["2018", "2019", "2020"]
    result = cso._cat_index_to_dict(idx_list)
    assert result == {"2018": 0, "2019": 1, "2020": 2}


def test_cat_index_to_dict_dict_form():
    """Test dict-form category index is returned unchanged."""
    idx_dict = {"2018": 0, "2019": 1}
    result = cso._cat_index_to_dict(idx_dict)
    assert result == {"2018": 0, "2019": 1}
