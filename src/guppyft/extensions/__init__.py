"""HUGR extension definitions for QEC codes."""

from guppyft.extensions import helix, iceberg, self_dual_k1, std, steane, toy_k2
from guppyft.extensions.helix import HelixOpsExtension, HelixTypesExtension
from guppyft.extensions.iceberg import IcebergOpsExtension, IcebergTypesExtension
from guppyft.extensions.self_dual_k1 import (
    SelfDualK1OpsExtension,
    SelfDualK1TypesExtension,
)
from guppyft.extensions.std import StdOpsExtension, StdTypesExtension
from guppyft.extensions.steane import SteaneOpsExtension, SteaneTypesExtension
from guppyft.extensions.toy_k2 import ToyK2OpsExtension, ToyK2TypesExtension

__all__ = [
    "helix",
    "helix_ops",
    "helix_types",
    "iceberg",
    "iceberg_ops",
    "iceberg_types",
    "self_dual_k1",
    "self_dual_k1_ops",
    "self_dual_k1_types",
    "std",
    "std_ops",
    "std_types",
    "steane",
    "steane_ops",
    "steane_types",
    "toy_k2",
    "toy_k2_ops",
    "toy_k2_types",
]

helix_ops: HelixOpsExtension = helix.HelixOpsExtension()
helix_types: HelixTypesExtension = helix.HelixTypesExtension()
iceberg_ops: IcebergOpsExtension = iceberg.IcebergOpsExtension()
iceberg_types: IcebergTypesExtension = iceberg.IcebergTypesExtension()
self_dual_k1_ops: SelfDualK1OpsExtension = self_dual_k1.SelfDualK1OpsExtension()
self_dual_k1_types: SelfDualK1TypesExtension = self_dual_k1.SelfDualK1TypesExtension()
steane_ops: SteaneOpsExtension = steane.SteaneOpsExtension()
steane_types: SteaneTypesExtension = steane.SteaneTypesExtension()
std_ops: StdOpsExtension = std.StdOpsExtension()
std_types: StdTypesExtension = std.StdTypesExtension()
toy_k2_ops: ToyK2OpsExtension = toy_k2.ToyK2OpsExtension()
toy_k2_types: ToyK2TypesExtension = toy_k2.ToyK2TypesExtension()
