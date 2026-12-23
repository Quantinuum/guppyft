//! Extension providing logical operations on Steane codeblocks.

use std::sync::{Arc, LazyLock};

use crate::steane::types::{logical_measurement_type, logical_qubit_type};
use hugr::extension::prelude::bool_t;
use hugr::{
    Extension,
    extension::{ExtensionId, SignatureFunc, simple_op::MakeOpDef},
    types::{FuncValueType, Signature, TypeArg},
};
use tket::extension::rotation::rotation_type;

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId = ExtensionId::new_unchecked("guppyft.steane.ops");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 2, 3);

/// Extension for logical Steane operations.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(EXTENSION_ID, VERSION, |extension, extension_ref| {
        SteaneOpDef::load_all_ops(extension, extension_ref).unwrap();
    })
});

guppyft_macros::op_extension_no_args! {
    /// Logical Steane operations.
    match SteaneOp {
        /// Prepare a logical zero state.
        prep_zero => sig_qubits(0, 1),
        /// Free a qubit.
        free => sig_qubits(1, 0),
        /// Destructive measurement of a logical qubit in the Z basis.
        measure_z => {
            FuncValueType::new(vec![logical_qubit_type()], vec![logical_measurement_type()])
            .into()
        }
        /// Decode
        decode => FuncValueType::new(vec![logical_measurement_type()], vec![bool_t()]).into(),
        /// Perform a QEC cycle on logical qubit
        qec_cycle => {
            FuncValueType::new(vec![logical_qubit_type()], vec![logical_qubit_type()]).into()
        }
        /// X gate.
        x => sig_qubits(1, 1),
        /// Y gate.
        y => sig_qubits(1, 1),
        /// Z gate.
        z => sig_qubits(1, 1),
        /// H gate.
        h => sig_qubits(1, 1),
        /// S gate.
        s => sig_qubits(1, 1),
        /// S dagger gate.
        sdg => sig_qubits(1, 1),
        /// Rz gate
        rz => FuncValueType::new(
            vec![logical_qubit_type(), rotation_type()],
            [logical_qubit_type()],
        )
        .into(),
        /// Prepare a magic state that can be used to produce T-like states (T and Tdg).
        prep_t_state => sig_qubits(0, 1),
        /// Perform a T gate by injecting a magic state.
        inject_t => sig_qubits(2, 1),
        /// Perform a Tdg gate by injecting a magic state.
        inject_tdg => sig_qubits(2, 1),
        /// CX gate.
        cx => sig_qubits(2, 2),
        /// CZ gate.
        cz => sig_qubits(2, 2),
        /// Swap of two qubits.
        swap => sig_qubits(2, 2),
    }
}

impl SteaneOpDef {
    /// Initialize a [`ConcreteSteaneOp`] from a [`SteaneOpDef`].
    #[must_use]
    pub fn instantiate_no_args(self) -> ConcreteSteaneOp {
        ConcreteSteaneOp { def: self }
    }
}

/// Signature of an operation consisting only of logical qubits
fn sig_qubits(n_qubits_in: usize, n_qubits_out: usize) -> SignatureFunc {
    Signature::new(
        vec![logical_qubit_type(); n_qubits_in],
        vec![logical_qubit_type(); n_qubits_out],
    )
    .into()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::steane::types::EXTENSION as types_extension;
    use hugr::extension::simple_op::MakeRegisteredOp;
    use hugr::{
        HugrView,
        builder::{Dataflow, DataflowSubContainer, HugrBuilder, ModuleBuilder},
        envelope::{EnvelopeConfig, EnvelopeFormat, read_envelope, write_envelope},
        extension::ExtensionRegistry,
        ops::DataflowOpTrait,
        package::Package,
        std_extensions::std_reg,
        types::Signature,
    };
    use std::error::Error;

    #[test]
    fn test_steane_ops_extension() {
        assert_eq!(EXTENSION.name() as &str, "guppyft.steane.ops");
        assert_eq!(EXTENSION.types().count(), 0);
        assert_eq!(EXTENSION.operations().count(), 18);
    }

    #[test]
    fn test_signatures() {
        assert_eq!(
            SteaneOpDef::x
                .instantiate_no_args()
                .to_extension_op()
                .unwrap()
                .signature()
                .as_ref(),
            &Signature::new([logical_qubit_type()], [logical_qubit_type()])
        );
    }

    #[test]
    fn test_linear_ops() -> Result<(), Box<dyn Error>> {
        let mut module_builder = ModuleBuilder::new();
        let signature = Signature::new_endo(vec![logical_qubit_type(); 2]);
        let mut f_build = module_builder.define_function("main", signature)?;
        let wires: Vec<_> = f_build.input_wires().collect();
        let mut linear = f_build.as_circuit(wires);
        linear
            .append(EXTENSION.instantiate_extension_op("x", [])?, [0])?
            .append(EXTENSION.instantiate_extension_op("y", [])?, [0])?
            .append(EXTENSION.instantiate_extension_op("z", [])?, [0])?
            .append(EXTENSION.instantiate_extension_op("h", [])?, [0])?
            .append(EXTENSION.instantiate_extension_op("s", [])?, [0])?
            .append(EXTENSION.instantiate_extension_op("sdg", [])?, [0])?
            .append(EXTENSION.instantiate_extension_op("cx", [])?, [0, 1])?
            .append(EXTENSION.instantiate_extension_op("cz", [])?, [0, 1])?
            .append(EXTENSION.instantiate_extension_op("swap", [])?, [0, 1])?;
        let outs = linear.finish();
        f_build.finish_with_outputs(outs)?;
        let h = module_builder.finish_hugr()?;
        h.validate()?;
        Ok(())
    }

    #[test]
    fn test_prep_free_measure_decode() -> Result<(), Box<dyn Error>> {
        let prep_zero = EXTENSION.instantiate_extension_op("prep_zero", [])?;
        let free = EXTENSION.instantiate_extension_op("free", [])?;
        let measure_z = EXTENSION.instantiate_extension_op("measure_z", [])?;
        let decode = EXTENSION.instantiate_extension_op("decode", [])?;
        let prep_t_state = EXTENSION.instantiate_extension_op("prep_t_state", [])?;
        let inject_t = EXTENSION.instantiate_extension_op("inject_t", [])?;
        let inject_tdg = EXTENSION.instantiate_extension_op("inject_tdg", [])?;

        let mut module_builder = ModuleBuilder::new();
        let signature = Signature::new(
            vec![logical_qubit_type()],
            vec![bool_t(), logical_qubit_type(), logical_qubit_type()],
        );
        let mut f_build = module_builder.define_function("main", signature)?;

        let handle = f_build.add_dataflow_op(free, f_build.input_wires())?;
        assert_eq!(handle.outputs().count(), 0);

        let handle = f_build.add_dataflow_op(prep_zero.clone(), vec![])?;
        let handle = f_build.add_dataflow_op(measure_z, handle.outputs())?;
        let [bool_wire] = f_build
            .add_dataflow_op(decode, handle.outputs())?
            .outputs_arr();

        let [magic] = f_build
            .add_dataflow_op(prep_t_state.clone(), vec![])?
            .outputs_arr();
        let [qubit_1] = f_build
            .add_dataflow_op(prep_zero.clone(), vec![])?
            .outputs_arr();
        let [qubit_1] = f_build
            .add_dataflow_op(inject_t, vec![qubit_1, magic])?
            .outputs_arr();

        let [magic] = f_build.add_dataflow_op(prep_t_state, vec![])?.outputs_arr();
        let [qubit_2] = f_build.add_dataflow_op(prep_zero, vec![])?.outputs_arr();
        let [qubit_2] = f_build
            .add_dataflow_op(inject_tdg, vec![qubit_2, magic])?
            .outputs_arr();

        f_build.finish_with_outputs([bool_wire, qubit_1, qubit_2])?;
        let h = module_builder.finish_hugr()?;
        h.validate()?;
        Ok(())
    }

    #[test]
    fn test_serialization() {
        let qubit = logical_qubit_type();
        let x = EXTENSION.instantiate_extension_op("x", []).unwrap();
        let mut module_builder = ModuleBuilder::new();
        let signature = Signature::new_endo(vec![qubit]);
        let mut f_build = module_builder.define_function("main", signature).unwrap();
        let wires: Vec<_> = f_build.input_wires().collect();
        let mut linear = f_build.as_circuit(wires);
        linear.append(x, [0]).unwrap();
        let outs = linear.finish();
        f_build.finish_with_outputs(outs).unwrap();
        let h = module_builder.finish_hugr().unwrap();
        let package = Package::new([h]);
        let mut bytes: Vec<u8> = Vec::new();
        write_envelope(
            &mut bytes,
            &package,
            EnvelopeConfig::new(EnvelopeFormat::ModelWithExtensions),
        )
        .unwrap();
        let buff = std::io::BufReader::new(bytes.as_slice());
        let mut reg: ExtensionRegistry = std_reg();
        reg.extend([types_extension.clone(), EXTENSION.clone()]);
        let (_, package1) = read_envelope(buff, &reg).unwrap();
        let h1 = &package1.modules[0];
        h1.validate().unwrap();
    }
}
