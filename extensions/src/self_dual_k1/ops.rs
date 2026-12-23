//! Logical operations on [[n, 1, d]] self-dual CSS code blocks.

use std::sync::{Arc, LazyLock};

use hugr::{
    Extension,
    extension::ExtensionId,
    types::{FuncValueType, PolyFuncTypeRV, TypeArg, type_param::TypeParam},
};

use tket::extension::rotation::rotation_type;

use super::types::{block_type, syndrome_type};
use crate::std::types::logical_measurement_type;

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId = ExtensionId::new_static_unchecked("guppyft.self_dual_k1.ops");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 1, 0);

/// Extension for logical self-dual CSS code operations, parametrized by `n` and `d`,
/// with `s = n - 1` for syndrome operations.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(EXTENSION_ID, VERSION, |extension, extension_ref| {
        let nat = TypeParam::max_nat_kind();
        let n = TypeArg::new_var_use(0, nat.clone());
        let d = TypeArg::new_var_use(1, nat.clone());
        let s = TypeArg::new_var_use(2, nat.clone());
        let block = block_type(n, d);
        let syndrome = syndrome_type(s);
        let one_block = FuncValueType::new_endo(vec![block.clone()]);
        let two_blocks = FuncValueType::new_endo(vec![block.clone(), block.clone()]);
        let inject = FuncValueType::new(vec![block.clone(), block.clone()], vec![block.clone()]);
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
            (
                "measure_syndrome",
                "Measure the syndrome of a block without consuming it.",
                FuncValueType::new(vec![block.clone()], vec![block.clone(), syndrome.clone()]),
            ),
            (
                "decode_syndrome",
                "Submit the syndrome to the decoder and update the code block accordingly.",
                FuncValueType::new(vec![block.clone(), syndrome], vec![block.clone()]),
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
                two_blocks.clone(),
            ),
            ("cz", "Apply a logical CZ gate.", two_blocks),
            (
                "prep_tplus",
                "Prepare a block in the logical T|+> state.",
                FuncValueType::new(vec![], vec![block.clone()]),
            ),
            (
                "inject_t",
                "Apply T to the first block, consuming the second block in the T|+> state.",
                inject.clone(),
            ),
            (
                "inject_tdg",
                "Apply T dagger to the first block, consuming the second block in the T|+> state.",
                inject,
            ),
            (
                "measure_z",
                "Consume a block and measure its logical qubit in the Z basis.",
                FuncValueType::new(vec![block], vec![logical_measurement_type(1)]),
            ),
        ];
        for (name, description, signature) in operations {
            let num_params = match name {
                "measure_syndrome" | "decode_syndrome" => 3,
                _ => 2,
            };
            extension
                .add_op(
                    name.into(),
                    description.to_owned(),
                    PolyFuncTypeRV::new(vec![nat.clone(); num_params], signature),
                    extension_ref,
                )
                .unwrap();
        }
    })
});

#[cfg(test)]
mod tests {
    use super::*;
    use hugr::{
        HugrView,
        builder::{Dataflow, DataflowSubContainer, HugrBuilder, ModuleBuilder},
        envelope::{EnvelopeConfig, EnvelopeFormat, read_envelope, write_envelope},
        hugr::ValidationError,
        ops::DataflowOpTrait,
        package::Package,
        std_extensions::std_reg,
        types::Signature,
    };
    use std::error::Error;
    use tket::extension::rotation::ROTATION_EXTENSION;

    #[test]
    fn test_self_dual_k1_ops_extension() {
        assert_eq!(EXTENSION.name() as &str, "guppyft.self_dual_k1.ops");
        assert_eq!(EXTENSION.types().count(), 0);
        assert_eq!(EXTENSION.operations().count(), 17);
    }

    fn example_args(name: &str) -> Vec<TypeArg> {
        match name {
            "measure_syndrome" | "decode_syndrome" => vec![19.into(), 5.into(), 18.into()],
            _ => vec![19.into(), 5.into()],
        }
    }

    #[test]
    fn test_signatures_and_serialization() -> Result<(), Box<dyn Error>> {
        let block = || block_type(19, 5);
        let mut module = ModuleBuilder::new();
        for (name, _) in EXTENSION.operations() {
            let expected = match name.as_str() {
                "prep_zero" | "prep_tplus" => Signature::new(vec![], [block()]),
                "free" => Signature::new([block()], vec![]),
                "measure_syndrome" => Signature::new([block()], [block(), syndrome_type(18)]),
                "decode_syndrome" => Signature::new([block(), syndrome_type(18)], [block()]),
                "x" | "y" | "z" | "h" | "s" | "sdg" => Signature::new_endo([block()]),
                "rz" => Signature::new([block(), rotation_type()], [block()]),
                "cx" | "cz" => Signature::new_endo([block(), block()]),
                "inject_t" | "inject_tdg" => Signature::new([block(), block()], [block()]),
                "measure_z" => Signature::new([block()], [logical_measurement_type(1)]),
                _ => panic!("Unexpected SelfDualK1 operation {name}"),
            };
            let op = EXTENSION.instantiate_extension_op(name, example_args(name.as_str()))?;
            assert_eq!(op.signature().as_ref(), &expected, "{name}");
            let mut function = module.define_function(name.as_str(), expected)?;
            let outputs = function
                .add_dataflow_op(op, function.input_wires())?
                .outputs()
                .collect::<Vec<_>>();
            function.finish_with_outputs(outputs)?;
        }

        let package = Package::new([module.finish_hugr()?]);
        let mut bytes = Vec::new();
        write_envelope(
            &mut bytes,
            &package,
            EnvelopeConfig::new(EnvelopeFormat::ModelWithExtensions),
        )?;
        let mut registry = std_reg();
        registry.extend([
            crate::self_dual_k1::types::EXTENSION.clone(),
            EXTENSION.clone(),
            crate::std::types::EXTENSION.clone(),
            ROTATION_EXTENSION.clone(),
        ]);
        let (_, restored) = read_envelope(bytes.as_slice(), &registry)?;
        let graph = &restored.modules[0];
        graph.validate()?;
        for (name, _) in EXTENSION.operations() {
            let function = graph
                .nodes()
                .find(|&node| {
                    graph
                        .get_optype(node)
                        .as_func_defn()
                        .is_some_and(|f| f.func_name() == name.as_str())
                })
                .unwrap_or_else(|| panic!("Missing function {name}"));
            let mut ops = graph
                .children(function)
                .filter_map(|node| graph.get_optype(node).as_extension_op());
            let op = ops
                .next()
                .unwrap_or_else(|| panic!("Missing operation in {name}"));
            assert_eq!(op.extension_id(), &EXTENSION_ID);
            assert_eq!(op.unqualified_id(), name);
            assert_eq!(op.args(), example_args(name.as_str()));
            assert!(ops.next().is_none(), "Extra operation in {name}");
        }
        Ok(())
    }

    #[test]
    fn test_mismatched_syndrome_wire() -> Result<(), Box<dyn Error>> {
        for s in [17, 19] {
            let mut module = ModuleBuilder::new();
            let block = block_type(19, 5);
            let mut function = module.define_function(
                "main",
                Signature::new([block.clone(), syndrome_type(s)], [block]),
            )?;
            let op = EXTENSION
                .instantiate_extension_op("decode_syndrome", example_args("decode_syndrome"))?;
            let [out] = function
                .add_dataflow_op(op, function.input_wires())?
                .outputs_arr();
            function.finish_with_outputs([out])?;
            assert!(matches!(
                module.finish_hugr(),
                Err(ValidationError::IncompatiblePorts { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn test_mismatched_block_parameters() -> Result<(), Box<dyn Error>> {
        for (n, d) in [(17, 5), (19, 3)] {
            let mut module = ModuleBuilder::new();
            let mut function = module.define_function(
                "main",
                Signature::new([block_type(19, 5)], [block_type(n, d)]),
            )?;
            let op = EXTENSION.instantiate_extension_op("x", [n.into(), d.into()])?;
            let [out] = function
                .add_dataflow_op(op, function.input_wires())?
                .outputs_arr();
            function.finish_with_outputs([out])?;
            assert!(matches!(
                module.finish_hugr(),
                Err(ValidationError::IncompatiblePorts { .. })
            ));
        }
        Ok(())
    }
}
