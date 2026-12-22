"""Numbers of Figure 1, read by eye in the working paper (NBER 31788, October 2023, PDF page 50)."""
# technology: (use, use by employment, testing, testing by employment)
FIG1 = {"automated guided vehicles": (0.8, 2.5, 0.2, 1.2), "machine learning": (2.9, 8.5, 0.9, 4.3),
        "machine vision": (1.8, 5.1, 0.4, 2.1), "natural language processing": (1.3, 5.6, 0.5, 2.3),
        "voice recognition": (2.5, 9.6, 0.2, 3.0)}
ANY = (5.8, 18.2, 1.1, 2.0)
# firms using, by rising intensity
BARS = {"automated guided vehicles": (1300, 1000, 1500), "machine learning": (4800, 4600, 5300),
        "machine vision": (2900, 2800, 3800), "natural language processing": (2500, 1600, 2100),
        "voice recognition": (5800, 3200, 3000)}
TESTING_BARS = {"automated guided vehicles": 1000, "machine learning": 3700, "machine vision": 1900,
                "natural language processing": 2000, "voice recognition": 3400}
