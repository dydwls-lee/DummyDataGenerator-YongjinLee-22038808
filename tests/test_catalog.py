from dummy_data_generator.catalog import SAMPLE_NAMES, CUSTOMER_NAMES


def test_sample_names_pool_is_non_empty_list_of_strings():
    assert len(SAMPLE_NAMES) >= 5
    assert all(isinstance(name, str) and name for name in SAMPLE_NAMES)


def test_customer_names_pool_is_non_empty_list_of_strings():
    assert len(CUSTOMER_NAMES) >= 5
    assert all(isinstance(name, str) and name for name in CUSTOMER_NAMES)
