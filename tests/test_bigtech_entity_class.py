import bigtech_entity_class as c


def test_main_establishment_forced_operating():
    # Meta Platforms Ireland: huge rev/emp, but it is the named GDPR establishment
    assert c.classify_entity("IE462932", "6311", 88_612_000, 1738) == "operating"
    # Microsoft Ireland Operations likewise
    assert c.classify_entity("IE256796", "2620", 79_817_000, 2808) == "operating"


def test_holding_by_nace():
    # Apple Operations International: NACE 6499 other financial services
    assert c.classify_entity("IE076941", "6499", 223_360_000, 5) == "holding"
    # Microsoft Global Finance: NACE 7010 head offices, 3 employees
    assert c.classify_entity("IE348351", "7010", 912_000, 3) == "holding"


def test_operating_by_nace_and_floor():
    # TikTok Technology: data processing, 2708 staff (main establishment — exercises main override)
    assert c.classify_entity("IE635755", "6311", 865_000, 2708) == "operating"
    # Non-main-establishment entity: operating NACE + above employee floor, exercises NACE+floor branch
    assert c.classify_entity("IE999010", "6311", 865_000, 2708) == "operating"


def test_pass_through_signature_no_employees():
    # revenue present, employees ~0 -> holding even if NACE not in holding set
    assert c.classify_entity("IE999001", "4791", 1_000_000, 0) == "holding"
    assert c.classify_entity("IE999002", "4791", 1_000_000, None) == "holding"


def test_rev_per_emp_threshold():
    # rev/emp above 5000 th EUR (= EUR5m) -> holding for ambiguous NACE
    assert c.classify_entity("IE999003", "8299", 600_000, 10) == "holding"   # 60000 th/emp
    # below threshold, ambiguous NACE with staff -> operating-minor
    assert c.classify_entity("IE999004", "8299", 30_000, 20) == "operating"  # 1500 th/emp


def test_constants_present():
    assert "7010" in c.HOLDING_NACE and "6499" in c.HOLDING_NACE
    assert "6311" in c.OPERATING_NACE
    assert c.EMPLOYEE_FLOOR == 10
    assert c.REV_PER_EMP_THRESHOLD_TH == 5000
    assert "IE462932" in c.MAIN_ESTABLISHMENTS
