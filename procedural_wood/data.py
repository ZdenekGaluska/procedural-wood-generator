"""Data of the procedural wood: finishes, ring profiles and presets, with their sources.

Everything that is measured or estimated lives here, so the node code (nodes.py) only builds
the shader and the UI (__init__.py) only shows it. Colors are hex as in the Blender UI (sRGB).
"""

# -----------------------------------------------------------------------------
#  Finishes: measured mean color shift (ΔL*, Δa*, Δb*) + surface change
# -----------------------------------------------------------------------------
#  AGED      alder veneer, 5 months indoors behind window glass (Univ. Brașov, Series II)
#  OILED     light wood (guatambú), mean of 4 vegetable oils (agro.icm.edu.pl, Tables 4-7)
#  LACQUERED spruce + 2K PUR lacquer (Polymers 2023, 15, 747, Table 3) vs raw spruce
#            (J. Wood Sci. 2021) - two different studies, so only approximate

FINISHES = {
    "RAW":       dict(shift=(0.0, 0.0, 0.0),   roughness=1.0, coat=0.0),
    "AGED":      dict(shift=(-4.0, 2.0, 11.5), roughness=1.0, coat=0.0),
    "OILED":     dict(shift=(-7.7, 4.2, 7.1),  roughness=0.6, coat=0.0),
    "LACQUERED": dict(shift=(-7.1, 5.5, 8.1),  roughness=1.0, coat=1.0),
}


# -----------------------------------------------------------------------------
#  Annual ring profiles (used by build_rings in nodes.py)
# -----------------------------------------------------------------------------

# Year profile: black = earlywood (light wood), white = latewood (dark wood).
# Phase 0 is black in every profile → the sharp edge between two years (no growth in winter).
# The profiles differ only in how fast earlywood turns into latewood during the year.
RING_PROFILES = {
    "GRADUAL": [(0.000, "#000000"), (0.400, "#000000"), (0.620, "#404040"),
                (0.800, "#828282"), (0.930, "#CDCDCD"), (1.000, "#FFFFFF")],
    "MEDIUM":  [(0.000, "#000000"), (0.332, "#000000"), (0.417, "#656565"),
                (0.543, "#828282"), (0.803, "#CDCDCD"), (1.000, "#FFFFFF")],
    "ABRUPT":  [(0.000, "#000000"), (0.600, "#000000"), (0.680, "#828282"),
                (0.740, "#CDCDCD"), (0.780, "#FFFFFF"), (1.000, "#FFFFFF")],
}

# Latewood share of each profile as drawn = part of the year where the profile is ≥ 0.5
# (closer to the dark color than to the light one).
PROFILE_LATEWOOD = {"GRADUAL": 0.116, "MEDIUM": 0.289, "ABRUPT": 0.281}


# -----------------------------------------------------------------------------
#  Species presets
# -----------------------------------------------------------------------------
#  Colors: calibrated so the ring average matches the measured CIELAB mean of the species
#  (planed, untreated, dry wood; sources in preset_color_calibration.py), max ΔE ≈ 3.
#  Ring profile, density, knots, roughness: typical look of the species, estimated.

PRESETS = {
    # --- species (typical growth) ---
    "SPRUCE": dict(color_light="#EAD2AE", color_mid="#E4CBA6", color_dark="#C5A87E",
                   year_variation=0.1, ring_profile="GRADUAL", latewood=0.25, density=36,
                   roughness_light=0.6, roughness_dark=0.45,
                   knot_count=0, knot_ratio_min=110, knot_ratio_max=150, knot_death_min=15, knot_death_max=35),
    "FIR": dict(color_light="#EED8BA", color_mid="#E5CCAC", color_dark="#CFB38D",
                year_variation=0.1, ring_profile="MEDIUM", latewood=0.289, density=32,
                roughness_light=0.6, roughness_dark=0.45,
                knot_count=0, knot_ratio_min=100, knot_ratio_max=140, knot_death_min=15, knot_death_max=30),
    "PINE_SAP": dict(color_light="#FBE5C3", color_mid="#F2D9B6", color_dark="#D7B68D",
                     year_variation=0.1, ring_profile="ABRUPT", latewood=0.33, density=30,
                     roughness_light=0.65, roughness_dark=0.4,
                     knot_count=0, knot_ratio_min=70, knot_ratio_max=100, knot_death_min=8, knot_death_max=20),
    "PINE_HEART": dict(color_light="#FBE4BE", color_mid="#F0D4AB", color_dark="#D5AE81",
                       year_variation=0.1, ring_profile="ABRUPT", latewood=0.33, density=30,
                       roughness_light=0.65, roughness_dark=0.4,
                       knot_count=0, knot_ratio_min=70, knot_ratio_max=100, knot_death_min=8, knot_death_max=20),
    "LARCH": dict(color_light="#F0CEA6", color_mid="#D8AE85", color_dark="#BA885F",
                  year_variation=0.1, ring_profile="ABRUPT", latewood=0.281, density=26,
                  roughness_light=0.7, roughness_dark=0.35,
                  knot_count=0, knot_ratio_min=80, knot_ratio_max=120, knot_death_min=10, knot_death_max=30),
    "MAPLE": dict(color_light="#E9CDB4", color_mid="#E6C9B0", color_dark="#D7B699",
                  year_variation=0.1, ring_profile="MEDIUM", latewood=0.289, density=34,
                  roughness_light=0.5, roughness_dark=0.45,
                  knot_count=0),
    "BEECH": dict(color_light="#DABCA1", color_mid="#D4B599", color_dark="#C49F81",
                  year_variation=0.1, ring_profile="MEDIUM", latewood=0.289, density=30,
                  roughness_light=0.5, roughness_dark=0.4,
                  knot_count=0),
    "BIRCH": dict(color_light="#F2DEBB", color_mid="#F0DBB8", color_dark="#E4CDA7",
                  year_variation=0.1, ring_profile="GRADUAL", latewood=0.116, density=32,
                  roughness_light=0.5, roughness_dark=0.45,
                  knot_count=0),

    # --- same species, different growth site (structure from literature, colors of the species) ---
    # Alpine/Carpathian tonewood: ring 1.25 mm, latewood 26 %, very regular, straight stem
    "SPRUCE_RESONANCE": dict(color_light="#EAD2AE", color_mid="#E4CBA6", color_dark="#C5A87E",
                             year_variation=0.1, ring_profile="GRADUAL", latewood=0.26, density=72, spacing_strength=0.8,
                             roughness_light=0.6, roughness_dark=0.45,
                             lobe_strength=0.15, tilt_x=0,
                             knot_count=0, knot_ratio_min=110, knot_ratio_max=150, knot_death_min=15, knot_death_max=35),
    # Sudeten/Carpathian stands: ring 2.0 mm, latewood 25 %
    "SPRUCE_MOUNTAIN": dict(color_light="#EAD2AE", color_mid="#E4CBA6", color_dark="#C5A87E",
                            year_variation=0.1, ring_profile="GRADUAL", latewood=0.25, density=45,
                            roughness_light=0.6, roughness_dark=0.45,
                            knot_count=0, knot_ratio_min=110, knot_ratio_max=150, knot_death_min=15, knot_death_max=35),
    # Lowland (Masuria): ring 2.7 mm, latewood 23.6 %
    "SPRUCE_LOWLAND": dict(color_light="#EAD2AE", color_mid="#E4CBA6", color_dark="#C5A87E",
                           year_variation=0.1, ring_profile="GRADUAL", latewood=0.236, density=33,
                           roughness_light=0.6, roughness_dark=0.45,
                           knot_count=0, knot_ratio_min=110, knot_ratio_max=150, knot_death_min=15, knot_death_max=35),
    # Fertilized plantation: rings > 2x wider, less latewood (value estimated)
    "SPRUCE_FERTILIZED": dict(color_light="#EAD2AE", color_mid="#E4CBA6", color_dark="#C5A87E",
                              year_variation=0.1, ring_profile="GRADUAL", latewood=0.15, density=16, spacing_strength=2,
                              roughness_light=0.6, roughness_dark=0.45,
                              knot_count=0, knot_ratio_min=110, knot_ratio_max=150, knot_death_min=15, knot_death_max=35),
    # Northern Sweden 68 N: ring 1.45 mm, latewood ~25 %
    "PINE_LAPLAND": dict(color_light="#FBE4BE", color_mid="#F0D4AB", color_dark="#D5AE81",
                         year_variation=0.1, ring_profile="ABRUPT", latewood=0.25, density=52, spacing_strength=2,
                         roughness_light=0.65, roughness_dark=0.4,
                         knot_count=0, knot_ratio_min=70, knot_ratio_max=100, knot_death_min=8, knot_death_max=20),
    # Poland lowland, dominant tree: ring 3.44 mm, latewood 30 %
    "PINE_DOMINANT": dict(color_light="#FBE4BE", color_mid="#F0D4AB", color_dark="#D5AE81",
                          year_variation=0.1, ring_profile="ABRUPT", latewood=0.3, density=22, spacing_strength=2.5,
                          roughness_light=0.65, roughness_dark=0.4,
                          knot_count=0, knot_ratio_min=70, knot_ratio_max=100, knot_death_min=8, knot_death_max=20),
    # Same stand, suppressed tree: ring 1.54 mm, latewood 44.5 %
    "PINE_SUPPRESSED": dict(color_light="#FBE4BE", color_mid="#F0D4AB", color_dark="#D5AE81",
                            year_variation=0.1, ring_profile="ABRUPT", latewood=0.445, density=49,
                            roughness_light=0.65, roughness_dark=0.4,
                            knot_count=0, knot_ratio_min=70, knot_ratio_max=100, knot_death_min=8, knot_death_max=20),
}