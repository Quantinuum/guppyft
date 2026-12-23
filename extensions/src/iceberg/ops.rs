//! Extension providing logical operations on Iceberg codeblocks.

use hugr::{
    Extension,
    extension::{
        CustomValidator, ExtensionId, SignatureError, SignatureFunc, ValidateJustArgs,
        prelude::option_type, simple_op::MakeOpDef,
    },
    std_extensions::arithmetic::{float_types::float64_type, int_types::int_type},
    types::{FuncValueType, PolyFuncTypeRV, Signature, Type, TypeArg, type_param::TypeParam},
};
use std::sync::{Arc, LazyLock};
use tket::extension::measurement::measurement_type;

use crate::iceberg::types::{borrowed_block_tv, dynamic_logical_qubit_type, pre_block_tv};
use crate::std::types::logical_measurement_tv;

use super::types::block_tv;

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId = ExtensionId::new_unchecked("guppyft.iceberg.ops");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 5, 2);

/// Extension for logical Iceberg operations.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(EXTENSION_ID, VERSION, |extension, extension_ref| {
        IcebergOpDef::load_all_ops(extension, extension_ref).unwrap();
    })
});

guppyft_macros::op_extension! {
    /// Logical Iceberg operations.
    ///
    /// Those operations that are "addressable", i.e. are associated with one or
    /// more specific logical qubits within the block, take logical qubit indices
    /// as integer inputs. Invalid indices cause a runtime panic.
    match IcebergOp {
        /// X gate.
        x => sig_1_block(0, 1),
        /// Y gate.
        y => sig_1_block(0, 1),
        /// Z gate.
        z => sig_1_block(0, 1),
        /// X gate on two logical qubits within a block.
        xx_intrablock => sig_1_block(0, 2),
        /// Y gate on two logical qubits within a block.
        yy_intrablock => sig_1_block(0, 2),
        /// Z gate on two logical qubits within a block.
        zz_intrablock => sig_1_block(0, 2),
        /// X gate on all but one qubit.
        x_all_except_at => sig_1_block(0, 1),
        /// Z gate on all but one qubit.
        z_all_except_at => sig_1_block(0, 1),
        /// X gate on all qubits.
        x_all => sig_1_block(0, 0),
        /// Y gate on all qubits.
        y_all => sig_1_block(0, 0),
        /// Z gate on all qubits.
        z_all => sig_1_block(0, 0),
        /// X gate on one qubit with Z on all others.
        z_all_except_x_at => sig_1_block(0, 1),
        /// Z gate on one qubit with X on all others.
        x_all_except_z_at => sig_1_block(0, 1),
        /// Fan-out from one qubit to all others.
        fan_out => sig_1_block(0, 1),
        /// Fan-in to one qubit from all others.
        fan_in => sig_1_block(0, 1),
        /// Rx gate.
        rx => sig_1_block(1, 1),
        /// Rz gate.
        rz => sig_1_block(1, 1),
        /// Apply `exp(-i theta P / 2)`, with theta in radians.
        /// `P` is X on every logical qubit.
        pauli_exp_x_all => sig_1_block(1, 0),
        /// Apply `exp(-i theta P / 2)`, with theta in radians.
        /// `P` is Y on every logical qubit.
        pauli_exp_y_all => sig_1_block(1, 0),
        /// Apply `exp(-i theta P / 2)`, with theta in radians.
        /// `P` is Z on every logical qubit.
        pauli_exp_z_all => sig_1_block(1, 0),
        /// Apply `exp(-i theta P / 2)`, with theta in radians.
        /// `P` is X on every logical qubit except `i`, where it is I.
        pauli_exp_x_all_except_at => sig_1_block(1, 1),
        /// Apply `exp(-i theta P / 2)`, with theta in radians.
        /// `P` is Z on every logical qubit except `i`, where it is I.
        pauli_exp_z_all_except_at => sig_1_block(1, 1),
        /// Apply `exp(-i theta P / 2)`, with theta in radians.
        /// `P` is X on every logical qubit except `i`, where it is Z.
        pauli_exp_x_all_except_z_at => sig_1_block(1, 1),
        /// Apply `exp(-i theta P / 2)`, with theta in radians.
        /// `P` is Z on every logical qubit except `i`, where it is X.
        pauli_exp_z_all_except_x_at => sig_1_block(1, 1),
        /// H gate on all qubits.
        h_all => sig_1_block(0, 0),
        /// XXPhase gate on two logical qubits within a block.
        xx_phase_intrablock => sig_1_block(1, 2),
        /// YYPhase gate on two logical qubits within a block.
        yy_phase_intrablock => sig_1_block(1, 2),
        /// ZZPhase gate on two logical qubits within a block.
        zz_phase_intrablock => sig_1_block(1, 2),
        /// CX gate on two logical qubits within a block.
        cx_intrablock => sig_1_block(0, 2),
        /// Swap of two logical qubits within a block.
        swap_intrablock => sig_1_block(0, 2),
        /// XXPhase gate on one logical qubit in each of two different blocks.
        xx_phase_interblock => sig_2q_phase(1),
        /// YYPhase gate on one logical qubit in each of two different blocks.
        yy_phase_interblock => sig_2q_phase(1),
        /// ZZPhase gate on one logical qubit in each of two different blocks.
        zz_phase_interblock => sig_2q_phase(1),
        /// CX gate on one logical qubit in each of two different blocks.
        cx_interblock => sig_2q_phase(0),
        /// CX gates between all corresponding pairs of logical qubits in two blocks.
        cx_all => CustomValidator::new(
            PolyFuncTypeRV::new(
                vec![TypeParam::max_nat_kind()],
                FuncValueType::new_endo(vec_of_blocks_and_angles(2, 0)),
            ),
            ArgsValidator,
        )
        .into(),
        /// Prepare the all-zero state on a block.
        alloc_zero => CustomValidator::new(
            PolyFuncTypeRV::new(
                vec![TypeParam::max_nat_kind()],
                FuncValueType::new(
                    vec_of_blocks_and_angles(0, 0),
                    vec_of_blocks_and_angles(1, 0),
                ),
            ),
            ArgsValidator,
        )
        .into(),
        /// Attempt to prepare the all-zero state on a block.
        try_alloc_zero => CustomValidator::new(
            PolyFuncTypeRV::new(
                vec![TypeParam::max_nat_kind()],
                FuncValueType::new(vec_of_blocks_and_angles(0, 0), vec![pre_block_tv(0)]),
            ),
            ArgsValidator,
        )
        .into(),
        /// Check whether pre-block is in a logical state.
        check_pre_block => CustomValidator::new(
            PolyFuncTypeRV::new(
                vec![TypeParam::max_nat_kind()],
                FuncValueType::new(
                    vec![pre_block_tv(0)],
                    vec![option_type([block_tv(0)]).into()],
                ),
            ),
            ArgsValidator,
        )
        .into(),
        /// Free a block.
        free => CustomValidator::new(
            PolyFuncTypeRV::new(
                vec![TypeParam::max_nat_kind()],
                FuncValueType::new(
                    vec_of_blocks_and_angles(1, 0),
                    vec_of_blocks_and_angles(0, 0),
                ),
            ),
            ArgsValidator,
        )
        .into(),
        /// Syndrome measurement.
        measure_syndrome => CustomValidator::new(
            PolyFuncTypeRV::new(
                vec![TypeParam::max_nat_kind()],
                FuncValueType::new(
                    vec_of_blocks_and_angles(1, 0),
                    vec_of_blocks_and_measurements(1, 2),
                ),
            ),
            ArgsValidator,
        )
        .into(),
        /// Destructive measurement of all qubits.
        measure_all => CustomValidator::new(
            PolyFuncTypeRV::new(
                vec![TypeParam::max_nat_kind()],
                FuncValueType::new(
                    vec_of_blocks_and_angles(1, 0),
                    vec![logical_measurement_tv(0)],
                ),
            ),
            ArgsValidator,
        )
        .into(),
        /// Fallible non-destructive measurement of one qubit in the X basis.
        try_measure_one_x => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(
                vec_of_blocks_and_ints_and_angles(1, 1, 0),
                block_and_optional_measurement(),
            ),
        )
        .into(),
        /// Fallible non-destructive measurement of one qubit in the Z basis.
        try_measure_one_z => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(
                vec_of_blocks_and_ints_and_angles(1, 1, 0),
                block_and_optional_measurement(),
            ),
        )
        .into(),
        /// Destructive measurement of one qubit in the Z basis.
        measure_one_z => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(
                vec_of_blocks_and_ints_and_angles(1, 1, 0),
                vec![measurement_type(), block_tv(0)],
            ),
        )
        .into(),
        /// Allocate a dynamic logical qubit in the zero state.
        alloc_dynq => Signature::new(vec![], vec![dynamic_logical_qubit_type()]).into(),
        /// Try to allocate a dynamic logical qubit in the zero state.
        try_alloc_dynq => Signature::new(
            vec![],
            vec![option_type(vec![dynamic_logical_qubit_type()]).into()],
        )
        .into(),
        /// Free a dynamic logical qubit.
        free_dynq => Signature::new(vec![dynamic_logical_qubit_type()], vec![]).into(),
        /// X gate on a dynamic logical qubit.
        x_dynq => sig_qubits_angles(1, 0),
        /// Y gate on a dynamic logical qubit.
        y_dynq => sig_qubits_angles(1, 0),
        /// Z gate on a dynamic logical qubit.
        z_dynq => sig_qubits_angles(1, 0),
        /// Rx gate on a dynamic logical qubit.
        rx_dynq => sig_qubits_angles(1, 1),
        /// Rz gate on a dynamic logical qubit.
        rz_dynq => sig_qubits_angles(1, 1),
        /// XXPhase gate on two dynamic logical qubits.
        xx_phase_dynq => sig_qubits_angles(2, 1),
        /// YYPhase gate on two dynamic logical qubits.
        yy_phase_dynq => sig_qubits_angles(2, 1),
        /// ZZPhase gate on two dynamic logical qubits.
        zz_phase_dynq => sig_qubits_angles(2, 1),
        /// CX gate on two dynamic logical qubits.
        cx_dynq => sig_qubits_angles(2, 0),
        /// Fallible non-destructive measurement of a dynamic logical qubit in the X basis.
        try_measure_x_dynq => sig_qubit_meas(),
        /// Fallible non-destructive measurement of a dynamic logical qubit in the Z basis.
        try_measure_z_dynq => sig_qubit_meas(),
        /// Consume a dynamic logical qubit and request a Z measurement.
        measure_z_dynq => {
            Signature::new(vec![dynamic_logical_qubit_type()], vec![measurement_type()]).into()
        },
        /// Convert a block to a borrowed block to allow dynamic qubits to be borrowed.
        borrow => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(vec![block_tv(0)], vec![borrowed_block_tv(0)]),
        )
        .into(),
        /// Extraction of dynamic logical qubit from a borrowed block.
        take => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(
                vec![borrowed_block_tv(0), int_type(6)],
                vec![dynamic_logical_qubit_type(), borrowed_block_tv(0)],
            ),
        )
        .into(),
        /// Return a dynamic logical qubit to its originating block.
        put => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(
                vec![borrowed_block_tv(0), dynamic_logical_qubit_type()],
                vec![borrowed_block_tv(0)],
            ),
        )
        .into(),
        /// Convert a borrowed block (with all dynamic qubits returned) to a block.
        restore => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(vec![borrowed_block_tv(0)], vec![block_tv(0)]),
        )
        .into(),
    }
}

impl IcebergOpDef {
    /// Initialize a block operation with its block size.
    #[must_use]
    pub fn with_size(self, k: u64) -> ConcreteIcebergOp {
        ConcreteIcebergOp {
            def: self,
            args: vec![k.into()],
        }
    }
}

/// Validator for a single even block size of at least 2.
struct ArgsValidator;

impl ValidateJustArgs for ArgsValidator {
    fn validate(&self, arg_values: &[TypeArg]) -> Result<(), SignatureError> {
        let [k_arg] = arg_values else {
            return Err(SignatureError::InvalidTypeArgs);
        };
        let Some(k) = k_arg.as_nat() else {
            // Variable type arguments cannot be checked until instantiated.
            return Ok(());
        };
        if k == 0 || k % 2 == 1 {
            return Err(SignatureError::InvalidTypeArgs);
        }
        Ok(())
    }
}

fn vec_of_blocks_and_angles(n_blocks: usize, n_angles: usize) -> Vec<Type> {
    let mut types: Vec<Type> = vec![block_tv(0); n_blocks];
    types.extend(vec![float64_type(); n_angles]);
    types
}

fn vec_of_blocks_and_ints_and_angles(
    n_blocks: usize,
    n_indices: usize,
    n_angles: usize,
) -> Vec<Type> {
    let mut types: Vec<Type> = vec![block_tv(0); n_blocks];
    types.extend(vec![int_type(6); n_indices]);
    types.extend(vec![float64_type(); n_angles]);
    types
}

/// A vector consisting of measurement types followed by block types.
/// (Block types last because used as output row and guppylang expects this.)
fn vec_of_blocks_and_measurements(n_blocks: usize, n_bools: usize) -> Vec<Type> {
    let mut types: Vec<Type> = vec![measurement_type(); n_bools];
    types.extend(vec![block_tv(0); n_blocks]);
    types
}

fn optional_measurement() -> Type {
    option_type(vec![measurement_type()]).into()
}

/// A vector consisting of an optional-measurement type followed by a block
/// type. (Block type last because used as output row and guppylang expects
/// this.)
fn block_and_optional_measurement() -> Vec<Type> {
    vec![optional_measurement(), block_tv(0)]
}

/// Signature of a block operation with angle and integer index inputs.
fn sig_1_block(n_angles: usize, n_indices: usize) -> SignatureFunc {
    let signature = PolyFuncTypeRV::new(
        vec![TypeParam::max_nat_kind()],
        FuncValueType::new(
            vec_of_blocks_and_ints_and_angles(1, n_indices, n_angles),
            vec_of_blocks_and_ints_and_angles(1, 0, 0),
        ),
    );
    if n_indices == 0 {
        CustomValidator::new(signature, ArgsValidator).into()
    } else {
        signature.into()
    }
}

/// Signature of a two-qubit gate between blocks with angle inputs.
fn sig_2q_phase(n_angles: usize) -> SignatureFunc {
    PolyFuncTypeRV::new(
        vec![TypeParam::max_nat_kind()],
        FuncValueType::new(
            vec_of_blocks_and_ints_and_angles(2, 2, n_angles),
            vec_of_blocks_and_ints_and_angles(2, 0, 0),
        ),
    )
    .into()
}

/// Signature of an operation that acts on a number of dynamic logical qubits
/// with a number of additional angle qubits.
fn sig_qubits_angles(n_qubits: usize, n_angles: usize) -> SignatureFunc {
    let mut in_types: Vec<Type> = vec![dynamic_logical_qubit_type(); n_qubits];
    let out_types: Vec<Type> = in_types.clone();
    in_types.extend(vec![float64_type(); n_angles]);
    Signature::new(in_types, out_types).into()
}

/// Signature of a fallible non-destructive measurement on a dynamic logical
/// qubit.
fn sig_qubit_meas() -> SignatureFunc {
    Signature::new(
        vec![dynamic_logical_qubit_type()],
        vec![optional_measurement(), dynamic_logical_qubit_type()],
    )
    .into()
}

#[cfg(test)]
mod tests {
    use hugr::extension::simple_op::{HasConcrete, MakeExtensionOp, MakeRegisteredOp};
    use strum::IntoEnumIterator;

    use hugr::extension::prelude::UnwrapBuilder;
    use hugr::{
        CircuitUnit, HugrView, Wire,
        builder::{
            DFGBuilder, Dataflow, DataflowHugr, DataflowSubContainer, HugrBuilder, ModuleBuilder,
        },
        envelope::{EnvelopeConfig, EnvelopeFormat, read_envelope, write_envelope},
        extension::ExtensionRegistry,
        ops::DataflowOpTrait,
        package::Package,
        std_extensions::{
            arithmetic::{float_types::ConstF64, int_types::ConstInt},
            std_reg,
        },
        types::Signature,
    };

    use crate::iceberg::types::EXTENSION as types_extension;
    use crate::iceberg::types::block_type;
    use crate::std::types::logical_measurement_type;

    use super::*;

    #[test]
    fn test_iceberg_ops_extension() {
        assert_eq!(EXTENSION.name() as &str, "guppyft.iceberg.ops");
        assert_eq!(EXTENSION.types().count(), 0);
        assert_eq!(EXTENSION.operations().count(), 63);
    }

    #[test]
    fn test_signatures() {
        assert_eq!(
            IcebergOpDef::x
                .with_size(6)
                .to_extension_op()
                .unwrap()
                .signature()
                .as_ref(),
            &Signature::new([block_type(6), int_type(6)], [block_type(6)])
        );
    }

    #[test]
    fn test_pauli_exponential_signatures() {
        use IcebergOpDef::*;
        for k in [2, 4] {
            for (def, n_indices) in [
                (pauli_exp_x_all, 0),
                (pauli_exp_y_all, 0),
                (pauli_exp_z_all, 0),
                (pauli_exp_x_all_except_at, 1),
                (pauli_exp_z_all_except_at, 1),
                (pauli_exp_x_all_except_z_at, 1),
                (pauli_exp_z_all_except_x_at, 1),
            ] {
                let mut inputs = vec![block_type(k)];
                inputs.extend(vec![int_type(6); n_indices]);
                inputs.push(float64_type());
                assert_eq!(
                    def.with_size(k)
                        .to_extension_op()
                        .unwrap()
                        .signature()
                        .as_ref(),
                    &Signature::new(inputs, [block_type(k)])
                );
            }
        }
    }

    #[test]
    fn test_concrete_op_roundtrip() {
        for def in IcebergOpDef::iter() {
            let name = def.opdef_id();
            let args: Vec<TypeArg> = match def {
                IcebergOpDef::take
                | IcebergOpDef::borrow
                | IcebergOpDef::restore
                | IcebergOpDef::put => vec![2.into()],
                _ if name.ends_with("_dynq") => vec![],
                _ => vec![6.into()],
            };
            let expected = EXTENSION
                .instantiate_extension_op(&name, args.clone())
                .unwrap();
            let concrete = def.instantiate(&args).unwrap();
            assert_eq!(concrete.args, args);
            let op = concrete.to_extension_op().unwrap();
            assert_eq!(op.args(), expected.args());
            assert_eq!(op.signature(), expected.signature());

            let loaded = ConcreteIcebergOp::from_extension_op(&op).unwrap();
            assert_eq!(loaded.def, def);
            assert_eq!(loaded.args, args);
            let roundtrip = loaded.to_extension_op().unwrap();
            assert_eq!(roundtrip.args(), expected.args());
            assert_eq!(roundtrip.signature(), expected.signature());
        }
    }

    #[test]
    fn test_hugr_ops() {
        let block = block_type(6);
        let qubit = dynamic_logical_qubit_type();
        let x3 = EXTENSION.instantiate_extension_op("x", [6.into()]).unwrap();
        let x = EXTENSION.instantiate_extension_op("x", [6.into()]).unwrap();
        let z4 = EXTENSION.instantiate_extension_op("z", [6.into()]).unwrap();
        let yy14 = EXTENSION
            .instantiate_extension_op("yy_intrablock", [6.into()])
            .unwrap();
        let allx = EXTENSION
            .instantiate_extension_op("x_all", [6.into()])
            .unwrap();
        let allrz = EXTENSION
            .instantiate_extension_op("pauli_exp_z_all", [6.into()])
            .unwrap();
        let rz3 = EXTENSION
            .instantiate_extension_op("rz", [6.into()])
            .unwrap();
        let rx = EXTENSION
            .instantiate_extension_op("rx", [6.into()])
            .unwrap();
        let allbutonerz1 = EXTENSION
            .instantiate_extension_op("pauli_exp_z_all_except_at", [6.into()])
            .unwrap();
        let allh = EXTENSION
            .instantiate_extension_op("h_all", [6.into()])
            .unwrap();
        let yyphase05 = EXTENSION
            .instantiate_extension_op("yy_phase_intrablock", [6.into()])
            .unwrap();
        let xxphase = EXTENSION
            .instantiate_extension_op("xx_phase_intrablock", [6.into()])
            .unwrap();
        let zzphasebetweenblocks34 = EXTENSION
            .instantiate_extension_op("zz_phase_interblock", [6.into()])
            .unwrap();
        let zzphasebetweenblocks = EXTENSION
            .instantiate_extension_op("zz_phase_interblock", [6.into()])
            .unwrap();
        let cxtransverse = EXTENSION
            .instantiate_extension_op("cx_all", [6.into()])
            .unwrap();
        let cx23 = EXTENSION
            .instantiate_extension_op("cx_intrablock", [6.into()])
            .unwrap();
        let cx_intrablock = EXTENSION
            .instantiate_extension_op("cx_intrablock", [6.into()])
            .unwrap();
        let swap51 = EXTENSION
            .instantiate_extension_op("swap_intrablock", [6.into()])
            .unwrap();
        let rx_dynq = EXTENSION.instantiate_extension_op("rx_dynq", []).unwrap();
        let zz_phase_dynq = EXTENSION
            .instantiate_extension_op("zz_phase_dynq", [])
            .unwrap();
        let cx_dynq = EXTENSION.instantiate_extension_op("cx_dynq", []).unwrap();
        assert_eq!(x3.description(), "X gate.");
        assert_eq!(
            zzphasebetweenblocks.description(),
            "ZZPhase gate on one logical qubit in each of two different blocks."
        );
        let mut module_builder = ModuleBuilder::new();
        let mut types: Vec<Type> = vec![block; 2];
        types.extend(vec![qubit; 2]);
        let signature = Signature::new_endo(types);
        let mut f_build = module_builder.define_function("main", signature).unwrap();
        let wires: Vec<_> = f_build.input_wires().collect();
        let mut linear = f_build.as_circuit(wires);
        let idx0 = linear.add_constant(ConstInt::new_u(6, 3).unwrap());
        linear
            .append_and_consume(x3, [CircuitUnit::Linear(0), CircuitUnit::Wire(idx0)])
            .unwrap();
        let index2 = linear.add_constant(ConstInt::new_u(6, 2).unwrap());
        let index5 = linear.add_constant(ConstInt::new_u(6, 5).unwrap());
        linear
            .append_and_consume(x, [CircuitUnit::Linear(0), CircuitUnit::Wire(index2)])
            .unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 4).unwrap());
        linear
            .append_and_consume(z4, [CircuitUnit::Linear(0), CircuitUnit::Wire(idx0)])
            .unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 1).unwrap());
        let idx1 = linear.add_constant(ConstInt::new_u(6, 4).unwrap());
        linear
            .append_and_consume(
                yy14,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(idx0),
                    CircuitUnit::Wire(idx1),
                ],
            )
            .unwrap();
        linear.append(allx, [0]).unwrap();
        let angle = linear.add_constant(ConstF64::new(0.25));
        linear
            .append_and_consume(allrz, [CircuitUnit::Linear(0), CircuitUnit::Wire(angle)])
            .unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 3).unwrap());
        linear
            .append_and_consume(
                rz3,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(idx0),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        linear
            .append_and_consume(
                rx,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(index2),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        linear
            .append_and_consume(rx_dynq, [CircuitUnit::Linear(2), CircuitUnit::Wire(angle)])
            .unwrap();
        linear
            .append_and_consume(
                zz_phase_dynq,
                [
                    CircuitUnit::Linear(2),
                    CircuitUnit::Linear(3),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        linear
            .append_and_consume(cx_dynq, [CircuitUnit::Linear(2), CircuitUnit::Linear(3)])
            .unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 1).unwrap());
        linear
            .append_and_consume(
                allbutonerz1,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(idx0),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        linear.append(allh, [0]).unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 0).unwrap());
        let idx1 = linear.add_constant(ConstInt::new_u(6, 5).unwrap());
        linear
            .append_and_consume(
                yyphase05,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(idx0),
                    CircuitUnit::Wire(idx1),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        linear
            .append_and_consume(
                xxphase,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(index2),
                    CircuitUnit::Wire(index5),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 3).unwrap());
        let idx1 = linear.add_constant(ConstInt::new_u(6, 4).unwrap());
        linear
            .append_and_consume(
                zzphasebetweenblocks34,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Linear(1),
                    CircuitUnit::Wire(idx0),
                    CircuitUnit::Wire(idx1),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        linear
            .append_and_consume(
                zzphasebetweenblocks,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Linear(1),
                    CircuitUnit::Wire(index2),
                    CircuitUnit::Wire(index5),
                    CircuitUnit::Wire(angle),
                ],
            )
            .unwrap();
        linear.append(cxtransverse, [0, 1]).unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 2).unwrap());
        let idx1 = linear.add_constant(ConstInt::new_u(6, 3).unwrap());
        linear
            .append_and_consume(
                cx23,
                [
                    CircuitUnit::Linear(1),
                    CircuitUnit::Wire(idx0),
                    CircuitUnit::Wire(idx1),
                ],
            )
            .unwrap();
        linear
            .append_and_consume(
                cx_intrablock,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(index2),
                    CircuitUnit::Wire(index5),
                ],
            )
            .unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 5).unwrap());
        let idx1 = linear.add_constant(ConstInt::new_u(6, 1).unwrap());
        linear
            .append_and_consume(
                swap51,
                [
                    CircuitUnit::Linear(0),
                    CircuitUnit::Wire(idx0),
                    CircuitUnit::Wire(idx1),
                ],
            )
            .unwrap();
        let outs = linear.finish();
        f_build.finish_with_outputs(outs).unwrap();
        let h = module_builder.finish_hugr().unwrap();
        h.validate().unwrap();
    }

    #[test]
    fn test_alloc_measure_free() {
        let alloczero = EXTENSION
            .instantiate_extension_op("alloc_zero", [8.into()])
            .unwrap();
        let allocqb = EXTENSION
            .instantiate_extension_op("alloc_dynq", [])
            .unwrap();
        let freeqb = EXTENSION.instantiate_extension_op("free_dynq", []).unwrap();
        let xqb = EXTENSION.instantiate_extension_op("x_dynq", []).unwrap();
        let measqb = EXTENSION
            .instantiate_extension_op("try_measure_z_dynq", [])
            .unwrap();
        let x3 = EXTENSION.instantiate_extension_op("x", [8.into()]).unwrap();
        let measuresyndrome = EXTENSION
            .instantiate_extension_op("measure_syndrome", [8.into()])
            .unwrap();
        let free = EXTENSION
            .instantiate_extension_op("free", [8.into()])
            .unwrap();
        let outputs: Vec<Type> = vec![
            measurement_type(),
            measurement_type(),
            optional_measurement(),
        ];
        let mut dfg_builder = DFGBuilder::new(Signature::new(vec![], outputs)).unwrap();
        let handle = dfg_builder.add_dataflow_op(alloczero, vec![]).unwrap();
        let index = dfg_builder.add_load_value(ConstInt::new_u(6, 3).unwrap());
        let handle = dfg_builder
            .add_dataflow_op(x3, [handle.out_wire(0), index])
            .unwrap();
        let handle = dfg_builder
            .add_dataflow_op(measuresyndrome, handle.outputs())
            .unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 3);
        let bool_wire_0 = wires[0];
        let bool_wire_1 = wires[1];
        let block_wire = wires[2];
        let handle = dfg_builder.add_dataflow_op(free, [block_wire]).unwrap();
        let outs: Vec<Wire> = handle.outputs().collect();
        assert!(outs.is_empty());
        let qubit_wire = dfg_builder.add_dataflow_op(allocqb, []).unwrap();
        let qubit_wire = dfg_builder
            .add_dataflow_op(xqb, qubit_wire.outputs())
            .unwrap();
        let handle = dfg_builder
            .add_dataflow_op(measqb, qubit_wire.outputs())
            .unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 2);
        let freed_h = dfg_builder.add_dataflow_op(freeqb, [wires[1]]).unwrap();
        assert_eq!(freed_h.outputs().count(), 0);
        let h = dfg_builder
            .finish_hugr_with_outputs([bool_wire_0, bool_wire_1, wires[0]])
            .unwrap();
        h.validate().unwrap();
    }

    #[test]
    fn test_try_alloc_measure() {
        let tryalloczero = EXTENSION
            .instantiate_extension_op("try_alloc_zero", [8.into()])
            .unwrap();
        let checkpreblock = EXTENSION
            .instantiate_extension_op("check_pre_block", [8.into()])
            .unwrap();
        let free = EXTENSION
            .instantiate_extension_op("free", [8.into()])
            .unwrap();

        let mut dfg_builder = DFGBuilder::new(Signature::new([], [])).unwrap();
        let handle = dfg_builder.add_dataflow_op(tryalloczero, vec![]).unwrap();
        let handle = dfg_builder
            .add_dataflow_op(checkpreblock, handle.outputs())
            .unwrap();
        let [block_wire] = dfg_builder
            .build_unwrap_sum(1, option_type([block_type(8)]), handle.out_wire(0))
            .unwrap();
        let handle = dfg_builder.add_dataflow_op(free, [block_wire]).unwrap();
        let outs: Vec<Wire> = handle.outputs().collect();
        assert!(outs.is_empty());
        let h = dfg_builder.finish_hugr_with_outputs([]).unwrap();
        h.validate().unwrap();
    }

    #[test]
    fn test_try_alloc_dynq() {
        let tryallocdynq = EXTENSION
            .instantiate_extension_op("try_alloc_dynq", [])
            .unwrap();
        let freedynq = EXTENSION.instantiate_extension_op("free_dynq", []).unwrap();
        let mut dfg_builder = DFGBuilder::new(Signature::new([], [])).unwrap();
        let handle = dfg_builder.add_dataflow_op(tryallocdynq, vec![]).unwrap();
        let [handle] = dfg_builder
            .build_unwrap_sum(
                1,
                option_type([dynamic_logical_qubit_type()]),
                handle.out_wire(0),
            )
            .unwrap();
        let handle = dfg_builder.add_dataflow_op(freedynq, [handle]).unwrap();
        let outs: Vec<Wire> = handle.outputs().collect();
        assert!(outs.is_empty());
        let h = dfg_builder.finish_hugr_with_outputs([]).unwrap();
        h.validate().unwrap();
    }

    #[test]
    fn test_measure_all() {
        let measureall = EXTENSION
            .instantiate_extension_op("measure_all", [4.into()])
            .unwrap();
        let mut dfg_builder = DFGBuilder::new(Signature::new(
            [block_type(4)],
            [logical_measurement_type(4)],
        ))
        .unwrap();
        let handle = dfg_builder
            .add_dataflow_op(measureall, dfg_builder.input_wires())
            .unwrap();
        let h = dfg_builder
            .finish_hugr_with_outputs(handle.outputs())
            .unwrap();
        h.validate().unwrap();
    }

    #[test]
    fn test_measure_one() {
        let measureonez0 = EXTENSION
            .instantiate_extension_op("try_measure_one_z", [2.into()])
            .unwrap();
        let measureonez1 = EXTENSION
            .instantiate_extension_op("try_measure_one_z", [2.into()])
            .unwrap();
        let measureonez = EXTENSION
            .instantiate_extension_op("try_measure_one_z", [2.into()])
            .unwrap();
        let allh = EXTENSION
            .instantiate_extension_op("h_all", [2.into()])
            .unwrap();
        let mut dfg_builder = DFGBuilder::new(Signature::new(
            vec![block_type(2)],
            vec![
                block_type(2),
                optional_measurement(),
                optional_measurement(),
                optional_measurement(),
            ],
        ))
        .unwrap();
        let handle = dfg_builder
            .add_dataflow_op(allh, dfg_builder.input_wires())
            .unwrap();
        let index0 = dfg_builder.add_load_value(ConstInt::new_u(6, 0).unwrap());
        let index1 = dfg_builder.add_load_value(ConstInt::new_u(6, 1).unwrap());
        let handle = dfg_builder
            .add_dataflow_op(measureonez0, [handle.out_wire(0), index0])
            .unwrap();
        let [maybe_c0, block] = handle.outputs_arr();
        let handle = dfg_builder
            .add_dataflow_op(measureonez1, [block, index1])
            .unwrap();
        let [maybe_c1, block] = handle.outputs_arr();
        let index0_wire = dfg_builder.add_load_value(ConstInt::new_u(6, 0).unwrap());
        let handle = dfg_builder
            .add_dataflow_op(measureonez, [block, index0_wire])
            .unwrap();
        let [maybe_c2, block] = handle.outputs_arr();
        let h = dfg_builder
            .finish_hugr_with_outputs(vec![block, maybe_c0, maybe_c1, maybe_c2])
            .unwrap();
        h.validate().unwrap();
    }

    #[test]
    fn test_borrowed_block_operations() {
        let take = EXTENSION
            .instantiate_extension_op("take", [6.into()])
            .unwrap();
        let borrow = EXTENSION
            .instantiate_extension_op("borrow", [6.into()])
            .unwrap();
        let restore = EXTENSION
            .instantiate_extension_op("restore", [6.into()])
            .unwrap();
        let put = EXTENSION
            .instantiate_extension_op("put", [6.into()])
            .unwrap();
        let cx_dynq = EXTENSION.instantiate_extension_op("cx_dynq", []).unwrap();
        let mut dfg_builder = DFGBuilder::new(Signature::new(
            vec![block_type(6), int_type(6), int_type(6), int_type(6)],
            vec![block_type(6)],
        ))
        .unwrap();
        let wires: Vec<Wire> = dfg_builder.input_wires().collect();
        assert_eq!(wires.len(), 4);
        let block = wires[0];
        let i0 = wires[1];
        let i1 = wires[2];
        let i2 = wires[3];
        // Convert to borrowed block
        let [bblock] = dfg_builder
            .add_dataflow_op(borrow, vec![block])
            .unwrap()
            .outputs_arr();
        // Borrow first qubit:
        let handle = dfg_builder
            .add_dataflow_op(take.clone(), vec![bblock, i0])
            .unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 2);
        let q0 = wires[0];
        let bblock = wires[1];
        // Borrow second qubit:
        let handle = dfg_builder
            .add_dataflow_op(take.clone(), vec![bblock, i1])
            .unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        let q1 = wires[0];
        let bblock = wires[1];
        // Do a CX on the borrowed qubits:
        let handle = dfg_builder
            .add_dataflow_op(cx_dynq.clone(), vec![q0, q1])
            .unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 2);
        let q0 = wires[0];
        let q1 = wires[1];
        // Borrow third qubit:
        let handle = dfg_builder.add_dataflow_op(take, vec![bblock, i2]).unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 2);
        let q2 = wires[0];
        let bblock = wires[1];
        // Do a CX with the first and third borrowed qubits.
        let handle = dfg_builder.add_dataflow_op(cx_dynq, vec![q0, q2]).unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 2);
        let q0 = wires[0];
        let q2 = wires[1];
        // Put the last two borrowed qubits back.
        let handle = dfg_builder
            .add_dataflow_op(put.clone(), vec![bblock, q1])
            .unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 1);
        let bblock = wires[0];
        let handle = dfg_builder
            .add_dataflow_op(put.clone(), vec![bblock, q2])
            .unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 1);
        let bblock = wires[0];
        // Put the first qubit back.
        let handle = dfg_builder.add_dataflow_op(put, vec![bblock, q0]).unwrap();
        let wires: Vec<Wire> = handle.outputs().collect();
        assert_eq!(wires.len(), 1);
        let bblock = wires[0];
        // Convert borrowed block back to block
        let [block] = dfg_builder
            .add_dataflow_op(restore, vec![bblock])
            .unwrap()
            .outputs_arr();
        let h = dfg_builder.finish_hugr_with_outputs(vec![block]).unwrap();
        h.validate().unwrap();
    }

    #[test]
    fn test_serialization() {
        let block = block_type(6);
        let x3 = EXTENSION.instantiate_extension_op("x", [6.into()]).unwrap();
        let mut module_builder = ModuleBuilder::new();
        let signature = Signature::new_endo(vec![block]);
        let mut f_build = module_builder.define_function("main", signature).unwrap();
        let wires: Vec<_> = f_build.input_wires().collect();
        let mut linear = f_build.as_circuit(wires);
        let idx0 = linear.add_constant(ConstInt::new_u(6, 3).unwrap());
        linear
            .append_and_consume(x3, [CircuitUnit::Linear(0), CircuitUnit::Wire(idx0)])
            .unwrap();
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

    #[test]
    fn test_mismatched_k() {
        let block = block_type(6);
        let x3 = EXTENSION.instantiate_extension_op("x", [6.into()]).unwrap();
        let x3_bad_k = EXTENSION.instantiate_extension_op("x", [4.into()]).unwrap();
        let mut module_builder = ModuleBuilder::new();
        let signature = Signature::new_endo(vec![block]);
        let mut f_build = module_builder.define_function("main", signature).unwrap();
        let wires: Vec<_> = f_build.input_wires().collect();
        let mut linear = f_build.as_circuit(wires);
        let idx0 = linear.add_constant(ConstInt::new_u(6, 3).unwrap());
        linear
            .append_and_consume(x3, [CircuitUnit::Linear(0), CircuitUnit::Wire(idx0)])
            .unwrap();
        let idx0 = linear.add_constant(ConstInt::new_u(6, 3).unwrap());
        linear
            .append_and_consume(x3_bad_k, [CircuitUnit::Linear(0), CircuitUnit::Wire(idx0)])
            .unwrap();
        let outs = linear.finish();
        f_build.finish_with_outputs(outs).unwrap();
        assert!(module_builder.finish_hugr().is_err());
    }

    #[test]
    fn test_invalid_ops() {
        assert!(
            EXTENSION
                .instantiate_extension_op("x", [6.into(), 0.into()])
                .is_err()
        );
        assert!(
            EXTENSION
                .instantiate_extension_op("xx_intrablock", [6.into(), 0.into(), 1.into()])
                .is_err()
        );
        assert!(
            EXTENSION
                .instantiate_extension_op("x", ["6".into()])
                .is_err()
        );
        assert!(
            EXTENSION
                .instantiate_extension_op("alloc_zero", [1.into()])
                .is_err()
        );
        assert!(
            EXTENSION
                .instantiate_extension_op("alloc_zero", [0.into()])
                .is_err()
        );
    }
}
