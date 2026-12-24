//! Extension providing standard ops for guppyft

use crate::std::types::logical_measurement_tv;
use hugr::Extension;
use hugr::extension::ExtensionId;
use hugr::extension::prelude::bool_t;
use hugr::extension::simple_op::MakeOpDef;
use hugr::std_extensions::collections::array::ArrayKind;
use hugr::std_extensions::collections::borrow_array::BorrowArray;
use hugr::types::type_param::TypeParam;
use hugr::types::{FuncValueType, PolyFuncTypeRV, TypeArg};
use std::sync::{Arc, LazyLock};

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId = ExtensionId::new_unchecked("guppyft.std.ops");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 1, 0);

/// Extension for guppyft.std operations.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(EXTENSION_ID, VERSION, |extension, extension_ref| {
        StdOpDef::load_all_ops(extension, extension_ref).unwrap();
    })
});

guppyft_macros::op_extension! {
    /// Standard operations
    match StdOp {
        /// decode measurement.
        decode => PolyFuncTypeRV::new(
            vec![TypeParam::max_nat_kind()],
            FuncValueType::new(
                vec![logical_measurement_tv(0)],
                vec![
                    BorrowArray::ty_parametric(
                        TypeArg::new_var_use(0, TypeParam::max_nat_kind()),
                        bool_t(),
                    )
                    .unwrap(),
                ],
            ),
        )
        .into(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::std::types::logical_measurement_type;
    use hugr::HugrView;
    use hugr::builder::{Dataflow, DataflowSubContainer, HugrBuilder, ModuleBuilder};
    use hugr::extension::simple_op::{HasConcrete, MakeRegisteredOp};
    use hugr::ops::DataflowOpTrait;
    use hugr::types::Signature;

    #[test]
    fn test_std_ops_extension() {
        assert_eq!(EXTENSION.name().to_string(), "guppyft.std.ops");
        assert_eq!(EXTENSION.types().count(), 0);
        assert_eq!(EXTENSION.operations().count(), 1);
    }

    #[test]
    fn test_signatures() {
        assert_eq!(
            StdOpDef::decode
                .instantiate(&[2.into()])
                .unwrap()
                .to_extension_op()
                .unwrap()
                .signature()
                .as_ref(),
            &Signature::new(
                [logical_measurement_type(2)],
                [BorrowArray::ty(2, bool_t())]
            )
        );
    }

    #[test]
    fn test_hugr() {
        let decode = EXTENSION
            .instantiate_extension_op("decode", [2.into()])
            .unwrap();

        let mut module_builder = ModuleBuilder::new();
        let mut foo = module_builder
            .define_function(
                "foo",
                Signature::new(
                    vec![logical_measurement_type(2)],
                    [BorrowArray::ty(2, bool_t())],
                ),
            )
            .unwrap();
        let outs = foo.add_dataflow_op(decode, foo.input_wires()).unwrap();
        foo.finish_with_outputs(outs.outputs()).unwrap();
        let h = module_builder.finish_hugr().unwrap();
        h.validate().unwrap();
    }
}
