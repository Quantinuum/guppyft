//! Logical block and syndrome types for [[n, 1, d]] self-dual CSS codes.

use std::sync::{Arc, LazyLock};

use hugr::{
    Extension,
    extension::ExtensionId,
    types::{CustomType, Type, TypeArg, TypeBound, TypeName, type_param::TypeParam},
};

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId =
    ExtensionId::new_static_unchecked("guppyft.self_dual_k1.types");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 1, 0);
/// Type name for a logical self-dual CSS code block.
pub const BLOCK_TYPENAME: TypeName = TypeName::new_inline("block");
/// Type name for a self-dual CSS code syndrome.
pub const SYNDROME_TYPENAME: TypeName = TypeName::new_inline("syndrome");

/// Opaque syndrome data for a self-dual CSS code block with parameters [[n, 1, d]].
pub fn syndrome_type(n: impl Into<TypeArg>, d: impl Into<TypeArg>) -> Type {
    CustomType::new(
        SYNDROME_TYPENAME,
        [n.into(), d.into()],
        EXTENSION_ID,
        VERSION,
        TypeBound::Copyable,
        &Arc::downgrade(&EXTENSION),
    )
    .into()
}

/// Type of a block encoding one logical qubit in `n` physical qubits with a distance `d`.
pub fn block_type(n: impl Into<TypeArg>, d: impl Into<TypeArg>) -> Type {
    CustomType::new(
        BLOCK_TYPENAME,
        [n.into(), d.into()],
        EXTENSION_ID,
        VERSION,
        TypeBound::Linear,
        &Arc::downgrade(&EXTENSION),
    )
    .into()
}

/// Extension for logical self-dual CSS code types.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(EXTENSION_ID, VERSION, |extension, extension_ref| {
        extension
            .add_type(
                BLOCK_TYPENAME,
                vec![TypeParam::max_nat_kind(); 2],
                "A [[n, 1, d]] self-dual CSS code block with n physical qubits and distance d."
                    .to_owned(),
                TypeBound::Linear.into(),
                extension_ref,
            )
            .unwrap();
        extension
            .add_type(
                SYNDROME_TYPENAME,
                vec![TypeParam::max_nat_kind(); 2],
                "Syndrome of a [[n, 1, d]] self-dual CSS code block.".to_owned(),
                TypeBound::Copyable.into(),
                extension_ref,
            )
            .unwrap();
    })
});

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_self_dual_k1_types_extension() {
        assert_eq!(EXTENSION.name() as &str, "guppyft.self_dual_k1.types");
        assert_eq!(EXTENSION.types().count(), 2);
        assert_eq!(EXTENSION.operations().count(), 0);
        assert!(syndrome_type(19, 5).copyable());
    }
}
