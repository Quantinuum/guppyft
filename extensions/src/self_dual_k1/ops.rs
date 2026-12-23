//! Logical operations on [[n, 1, d]] self-dual CSS code blocks.

use std::sync::{Arc, LazyLock};

use hugr::types::Type;
use hugr::{
    Extension,
    extension::{ExtensionId, SignatureFunc, simple_op::MakeOpDef},
    types::{FuncValueType, PolyFuncTypeRV, TypeArg, type_param::TypeParam},
};
use tket::extension::rotation::rotation_type;

use super::types::{block_type, syndrome_type};
use crate::std::types::logical_measurement_type;

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId = ExtensionId::new_static_unchecked("guppyft.self_dual_k1.ops");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 1, 0);

/// Extension for logical self-dual CSS code operations, parametrized by `n` and `d`.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(
        crate::toy_k2::ops::EXTENSION_ID,
        crate::toy_k2::ops::VERSION,
        |extension, extension_ref| {
            SelfDualK1OpDef::load_all_ops(extension, extension_ref).unwrap();
        },
    )
});

guppyft_macros::op_extension_no_args! {
    /// Logical self-dual CSS code operations, parametrized by `n` and `d`.
    match SelfDualK1Op {
        /// Prepare a block in the logical zero state.
        prep_zero => two_param_sig(FuncValueType::new(vec![], vec![arg_block()])),
        /// Free a logical block.
        free => two_param_sig(FuncValueType::new(vec![arg_block()], vec![])),
        /// Measure the syndrome of a block without consuming it.
        measure_syndrome => two_param_sig(FuncValueType::new(vec![arg_block()], vec![arg_block(), arg_syndrome()])),
        /// Submit the syndrome to the decoder and update the code block accordingly.
        decode_syndrome => two_param_sig(FuncValueType::new(vec![arg_block(), arg_syndrome()], vec![arg_block()])),
        /// Apply a logical X gate.
        x => two_param_sig(FuncValueType::new_endo(vec![arg_block()])),
        /// Apply a logical Y gate.
        y => two_param_sig(FuncValueType::new_endo(vec![arg_block()])),
        /// Apply a logical Z gate.
        z => two_param_sig(FuncValueType::new_endo(vec![arg_block()])),
        /// Apply a logical H gate.
        h => two_param_sig(FuncValueType::new_endo(vec![arg_block()])),
        /// Apply a logical S gate.
        s => two_param_sig(FuncValueType::new_endo(vec![arg_block()])),
        /// Apply a logical S dagger gate.
        sdg => two_param_sig(FuncValueType::new_endo(vec![arg_block()])),
        /// Apply a logical Z rotation.
        rz => two_param_sig(FuncValueType::new(vec![arg_block(), rotation_type()], vec![arg_block()])),
        /// Apply a logical CX gate from the first block to the second.
        cx => two_param_sig(FuncValueType::new_endo(vec![arg_block(), arg_block()])),
        /// Apply a logical CZ gate.
        cz => two_param_sig(FuncValueType::new_endo(vec![arg_block(), arg_block()])),
        /// Prepare a block in the logical T|+> state.
        prep_tplus => two_param_sig(FuncValueType::new(vec![], vec![arg_block()])),
        /// Apply T to the first block, consuming the second block in the T|+> state.
        inject_t => two_param_sig(FuncValueType::new(vec![arg_block(), arg_block()], vec![arg_block()])),
        /// Apply T dagger to the first block, consuming the second block in the T|+> state.
        inject_tdg => two_param_sig(FuncValueType::new(vec![arg_block(), arg_block()], vec![arg_block()])),
        /// Consume a block and measure its logical qubit in the Z basis.
        measure_z => two_param_sig(FuncValueType::new(vec![arg_block()], vec![logical_measurement_type(1)])),
    }
}

fn two_param_sig(sig: FuncValueType) -> SignatureFunc {
    PolyFuncTypeRV::new(vec![TypeParam::max_nat_kind(); 2], sig).into()
}

/// A block type with two type arguments `n` and `d`.
fn arg_block() -> Type {
    block_type(
        TypeArg::new_var_use(0, TypeParam::max_nat_kind()),
        TypeArg::new_var_use(1, TypeParam::max_nat_kind()),
    )
}

/// A syndrome type with a type arguments `n`.
fn arg_syndrome() -> Type {
    syndrome_type(TypeArg::new_var_use(0, TypeParam::max_nat_kind()))
}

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

    #[test]
    fn test_signatures_and_serialization() -> Result<(), Box<dyn Error>> {
        let block = || block_type(19, 5);
        let args = [TypeArg::from(19), TypeArg::from(5)];
        let mut module = ModuleBuilder::new();
        for (name, _) in EXTENSION.operations() {
            let expected = match name.as_str() {
                "prep_zero" | "prep_tplus" => Signature::new(vec![], [block()]),
                "free" => Signature::new([block()], vec![]),
                "measure_syndrome" => Signature::new([block()], [block(), syndrome_type(19)]),
                "decode_syndrome" => Signature::new([block(), syndrome_type(19)], [block()]),
                "x" | "y" | "z" | "h" | "s" | "sdg" => Signature::new_endo([block()]),
                "rz" => Signature::new([block(), rotation_type()], [block()]),
                "cx" | "cz" => Signature::new_endo([block(), block()]),
                "inject_t" | "inject_tdg" => Signature::new([block(), block()], [block()]),
                "measure_z" => Signature::new([block()], [logical_measurement_type(1)]),
                _ => panic!("Unexpected SelfDualK1 operation {name}"),
            };
            let op = EXTENSION.instantiate_extension_op(name, args.clone())?;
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
            assert_eq!(op.args(), args);
            assert!(ops.next().is_none(), "Extra operation in {name}");
        }
        Ok(())
    }

    #[test]
    fn test_mismatched_syndrome_wire() -> Result<(), Box<dyn Error>> {
        for n in [17, 18] {
            let mut module = ModuleBuilder::new();
            let block = block_type(19, 5);
            let mut function = module.define_function(
                "main",
                Signature::new([block.clone(), syndrome_type(n)], [block]),
            )?;
            let op =
                EXTENSION.instantiate_extension_op("decode_syndrome", [19.into(), 5.into()])?;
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
