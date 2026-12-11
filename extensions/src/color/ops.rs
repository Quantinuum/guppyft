//! Logical operations on color code blocks.

use std::sync::{Arc, LazyLock};

use hugr::{
    Extension,
    extension::ExtensionId,
    types::{FuncValueType, PolyFuncTypeRV, TypeArg, type_param::TypeParam},
};

use tket::extension::rotation::rotation_type;

use super::types::block_type;
use crate::std::types::logical_measurement_type;

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId = ExtensionId::new_unchecked("guppyft.color.ops");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 0, 1);

/// Extension for logical color code operations, parametrized by `n` and `d`.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(EXTENSION_ID, VERSION, |extension, extension_ref| {
        let nat = TypeParam::max_nat_kind();
        let block = block_type(
            TypeArg::new_var_use(0, nat.clone()),
            TypeArg::new_var_use(1, nat.clone()),
        );
        let one_block = FuncValueType::new_endo(vec![block.clone()]);
        let operations = [
            (
                "prep_zero",
                "Prepare a block in the logical zero state.",
                FuncValueType::new(vec![], vec![block.clone()]),
            ),
            (
                "free",
                "Free a logical block.",
                FuncValueType::new(vec![block.clone()], vec![]),
            ),
            ("x", "Apply a logical X gate.", one_block.clone()),
            ("y", "Apply a logical Y gate.", one_block.clone()),
            ("z", "Apply a logical Z gate.", one_block.clone()),
            ("h", "Apply a logical H gate.", one_block.clone()),
            ("s", "Apply a logical S gate.", one_block.clone()),
            ("sdg", "Apply a logical S dagger gate.", one_block),
            (
                "rz",
                "Apply a logical Z rotation.",
                FuncValueType::new(vec![block.clone(), rotation_type()], vec![block.clone()]),
            ),
            (
                "cx",
                "Apply a logical CX gate from the first block to the second.",
                FuncValueType::new_endo(vec![block.clone(), block.clone()]),
            ),
            (
                "measure_z",
                "Consume a block and measure its logical qubit in the Z basis.",
                FuncValueType::new(vec![block], vec![logical_measurement_type(1)]),
            ),
        ];
        for (name, description, signature) in operations {
            extension
                .add_op(
                    name.into(),
                    description.to_owned(),
                    PolyFuncTypeRV::new(vec![nat.clone(); 2], signature),
                    extension_ref,
                )
                .unwrap();
        }
    })
});
