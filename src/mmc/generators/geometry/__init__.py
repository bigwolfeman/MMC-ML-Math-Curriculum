"""
Geometry generators for staged geometry curriculum.

Legacy measurement generators are kept importable but de-indexed from active
geometry stages. Active high-SNR geometry strategy surfaces live in:
- Stage 9: Euclidean foundations
- Stage 10: Circle geometry
- Stage 11: Geometry synthesis / coordinate-vector bridge
"""

from mmc.generators.geometry.shapes import (
    AreaGenerator,
    PerimeterGenerator,
)
from mmc.generators.geometry.triangles import (
    PythagoreanTheoremGenerator,
    SimilarTrianglesGenerator,
)
from mmc.generators.geometry.coordinate import (
    DistanceFormulaGenerator,
    MidpointGenerator,
    SlopeGenerator,
)
from mmc.generators.geometry.angles import (
    AngleSumGenerator,
    ComplementarySupplementaryGenerator,
)
from mmc.generators.geometry.extended_geometry import (
    Volume3DGenerator,
    SurfaceAreaGenerator,
    DistancePointLineGenerator,
)
from mmc.generators.geometry.foundations_strategy import (
    AngleChaseTriangleGenerator,
    ParallelAngleChaseGenerator,
    IsoscelesAngleChaseGenerator,
    RightTriangleAltitudeGenerator,
    SimilarTriangleRatioGenerator,
    AreaRatioCommonHeightGenerator,
    SpecialRightTriangleGenerator,
)
from mmc.generators.geometry.circle_strategy import (
    InscribedAngleGenerator,
    CyclicQuadrilateralGenerator,
    TangentChordAngleGenerator,
    ChordIntersectionPowerGenerator,
    SecantTangentPowerGenerator,
    TangentLengthsEqualGenerator,
    RadicalAxisPowerGenerator,
)
from mmc.generators.geometry.missing_topics import (
    HeronExactAreaGenerator,
    AngleBisectorTheoremGenerator,
    ExternalSecantTangentAngleGenerator,
    LineCircleStrategyGenerator,
    RadianNativeBridgeGenerator,
    TrigRadianTriangleBridgeGenerator,
)
from mmc.generators.geometry.trig_bridge import (
    TrigFunctionDensityGenerator,
    TrigGeometryApplicationsGenerator,
)
from mmc.generators.geometry.synthesis_strategy import (
    CevaRatioGenerator,
    MenelausRatioGenerator,
    CentroidMedianRatioGenerator,
    CoordinateLineIntersectionGenerator,
    AffineSectionRatioGenerator,
    ReflectionRotationGenerator,
    ShoelaceAreaGenerator,
    PtolemyCyclicGenerator,
    StewartMedianGenerator,
    MassPointsGenerator,
    HomothetyScaleGenerator,
    InversionPowerGenerator,
    AngleBisectorRatioGenerator,
    ComplexRadianRotationBridgeGenerator,
)
from mmc.generators.geometry.coordinate_notation_bridge import (
    CoordinateSetNotationBridgeGenerator,
)
from mmc.generators.geometry.complex_plane_bridge import (
    ComplexPlaneNotationBridgeGenerator,
)
from mmc.generators.geometry.vector_matrix_bridge import (
    VectorMatrixGeometryBridgeGenerator,
)
from mmc.generators.geometry.synthesis_deep import (
    AuxiliaryParallelPerpendicularGenerator,
    AuxiliaryPointGenerator,
    BarycentricMassSynthesisGenerator,
    ComplexPlaneGeometryGenerator,
    DirectedAnglesGenerator,
    EulerNinePointOrthocenterGenerator,
    GeometryMultiLemmaAssemblyGenerator,
    HomothetyScaleChainGenerator,
    IncenterExcenterGenerator,
    InversionCircleLineGenerator,
    MiquelConfigurationsGenerator,
    ProveCyclicGenerator,
    ProveTangentParallelGenerator,
    SimsonPedalGenerator,
    SpiralSimilarityGenerator,
)
from mmc.generators.geometry.question_variants import (
    TheoremRecognitionGenerator,
)
from mmc.generators.geometry.radian_bridge import (
    AngularVelocityGenerator,
    ArcLengthRadianGenerator,
    CoterminalRadianGenerator,
    RadianConversionGenerator,
    ReferenceAngleSignGenerator,
    SectorAreaRadianGenerator,
    UnitCircleExactGenerator,
)
from mmc.generators.geometry.projective_affine_bridge import (
    AffineInvariantsGenerator,
    CrossRatioHarmonicGenerator,
    HomogeneousIncidenceGenerator,
    InversiveGeometrySystemGenerator,
    MobiusTransformSeedsGenerator,
    ProjectiveLinesDualityGenerator,
)
from mmc.generators.geometry.curved_geometry_bridge import (
    CurvedGeometryAssemblyGenerator,
    HyperbolicDiskHalfPlaneGenerator,
    HyperbolicModelConversionGenerator,
    LorentzKleinModelGenerator,
    SphereConeCalculusGeometryGenerator,
    SphericalRadianGeometryGenerator,
)
from mmc.generators.geometry.transform_selection_bridge import (
    TransformSelectionBridgeGenerator,
)
from mmc.generators.geometry.euclidea_circles import (
    ChordMidpointDistanceGenerator,
    IncircleTangentLengthGenerator,
    IntersectingChordsGenerator,
    RightAngleDotProductGenerator,
    TangentLengthPowerGenerator,
    ThalesDiameterGenerator,
)
from mmc.generators.geometry.euclidea_triangles import (
    LawOfCosinesSixtyGenerator,
)
from mmc.generators.geometry.euclidea_coordinates import (
    CircumcentreGenerator,
    HeronShortestPathGenerator,
    ParallelogramLawGenerator,
    PerpendicularBisectorGenerator,
    ReflectionInLineGenerator,
)

__all__ = [
    # Shapes
    "AreaGenerator",
    "PerimeterGenerator",
    # Triangles
    "PythagoreanTheoremGenerator",
    "SimilarTrianglesGenerator",
    # Coordinate geometry
    "DistanceFormulaGenerator",
    "MidpointGenerator",
    "SlopeGenerator",
    # Angles
    "AngleSumGenerator",
    "ComplementarySupplementaryGenerator",
    # Extended geometry (quarantined at stage -2; the five superseded
    # siblings were deleted 2026-08-01, see extended_geometry.__doc__)
    "Volume3DGenerator",
    "SurfaceAreaGenerator",
    "DistancePointLineGenerator",
    # Stage 9 foundations
    "AngleChaseTriangleGenerator",
    "ParallelAngleChaseGenerator",
    "IsoscelesAngleChaseGenerator",
    "RightTriangleAltitudeGenerator",
    "SimilarTriangleRatioGenerator",
    "AreaRatioCommonHeightGenerator",
    "SpecialRightTriangleGenerator",
    # Stage 10 circles
    "InscribedAngleGenerator",
    "CyclicQuadrilateralGenerator",
    "TangentChordAngleGenerator",
    "ChordIntersectionPowerGenerator",
    "SecantTangentPowerGenerator",
    "TangentLengthsEqualGenerator",
    "RadicalAxisPowerGenerator",
    "HeronExactAreaGenerator",
    "AngleBisectorTheoremGenerator",
    "ExternalSecantTangentAngleGenerator",
    "LineCircleStrategyGenerator",
    "RadianNativeBridgeGenerator",
    "TrigRadianTriangleBridgeGenerator",
    "TrigFunctionDensityGenerator",
    "TrigGeometryApplicationsGenerator",
    # Stage 11 synthesis
    "CevaRatioGenerator",
    "MenelausRatioGenerator",
    "CentroidMedianRatioGenerator",
    "CoordinateLineIntersectionGenerator",
    "AffineSectionRatioGenerator",
    "ReflectionRotationGenerator",
    "ShoelaceAreaGenerator",
    "PtolemyCyclicGenerator",
    "StewartMedianGenerator",
    "MassPointsGenerator",
    "HomothetyScaleGenerator",
    "InversionPowerGenerator",
    "AngleBisectorRatioGenerator",
    "ComplexRadianRotationBridgeGenerator",
    "CoordinateSetNotationBridgeGenerator",
    "ComplexPlaneNotationBridgeGenerator",
    "VectorMatrixGeometryBridgeGenerator",
    # Stage 21 synthesis
    "DirectedAnglesGenerator",
    "ProveCyclicGenerator",
    "ProveTangentParallelGenerator",
    "AuxiliaryPointGenerator",
    "AuxiliaryParallelPerpendicularGenerator",
    "SpiralSimilarityGenerator",
    "MiquelConfigurationsGenerator",
    "SimsonPedalGenerator",
    "EulerNinePointOrthocenterGenerator",
    "IncenterExcenterGenerator",
    "InversionCircleLineGenerator",
    "HomothetyScaleChainGenerator",
    "BarycentricMassSynthesisGenerator",
    "ComplexPlaneGeometryGenerator",
    "GeometryMultiLemmaAssemblyGenerator",
    "TheoremRecognitionGenerator",
    # Stage 63 radian-native bridge
    "RadianConversionGenerator",
    "CoterminalRadianGenerator",
    "ArcLengthRadianGenerator",
    "SectorAreaRadianGenerator",
    "UnitCircleExactGenerator",
    "ReferenceAngleSignGenerator",
    "AngularVelocityGenerator",
    # Stage 64 non-Euclidean and surface bridge
    "HomogeneousIncidenceGenerator",
    "ProjectiveLinesDualityGenerator",
    "CrossRatioHarmonicGenerator",
    "AffineInvariantsGenerator",
    "InversiveGeometrySystemGenerator",
    "MobiusTransformSeedsGenerator",
    "SphericalRadianGeometryGenerator",
    "HyperbolicDiskHalfPlaneGenerator",
    "LorentzKleinModelGenerator",
    "HyperbolicModelConversionGenerator",
    "SphereConeCalculusGeometryGenerator",
    "TransformSelectionBridgeGenerator",
    "CurvedGeometryAssemblyGenerator",
    # Euclidea-inspired siblings (GEOMETRY-VARIANTS-1), band 10
    "TangentLengthPowerGenerator",
    "ChordMidpointDistanceGenerator",
    "ThalesDiameterGenerator",
    "IncircleTangentLengthGenerator",
    "RightAngleDotProductGenerator",
    "IntersectingChordsGenerator",
    # Euclidea-inspired siblings (GEOMETRY-VARIANTS-1), band 9
    "LawOfCosinesSixtyGenerator",
    # Euclidea-inspired siblings (GEOMETRY-VARIANTS-1), band 11
    "CircumcentreGenerator",
    "PerpendicularBisectorGenerator",
    "ReflectionInLineGenerator",
    "ParallelogramLawGenerator",
    "HeronShortestPathGenerator",
]
